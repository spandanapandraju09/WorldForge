"""Conditional variational motion model for Phase 2 pinhole cameras."""
import math
import torch
from torch import nn
from torch.nn import functional as F


class MotionVAE(nn.Module):
    """Predict a backward sampling grid from the current RGB view and action."""
    def __init__(self, focal=240., turn=2., forward=.28, scale=1):
        super().__init__()
        y,x=torch.meshgrid(torch.arange(180*scale)+.5,torch.arange(320*scale)+.5,indexing='ij')
        x=x/scale
        y=y/scale
        uv=torch.stack(((x-160)/160,(y-90)/90))
        grids=[]
        for angle in [-turn,turn,0]:
            c,d=math.cos(math.radians(angle)),math.sin(math.radians(angle))
            denom=c-d*(x-160)/focal
            grids.append(torch.stack(((c*(x-160)+d*focal)/denom/160,uv[1]/denom)))
        # Forward baseline assumes all surfaces are seven metres away.
        grids[-1]=uv*(1-forward/7.)
        self.register_buffer('grids',torch.stack(grids))
        self.register_buffer('uv',uv)
        self.register_buffer('pixel',torch.tensor([1/160,1/90]).view(1,2,1,1))
        self.forward_m=forward
        self.context=nn.Sequential(nn.Conv2d(8,16,3,padding=1),nn.SiLU(),
            nn.Conv2d(16,24,3,padding=2,dilation=2),nn.SiLU(),
            nn.Conv2d(24,24,3,padding=4,dilation=4),nn.SiLU())
        self.prior=nn.Conv2d(24,8,1)
        self.posterior=nn.Sequential(nn.Conv2d(27,16,3,padding=1),nn.SiLU(),nn.Conv2d(16,8,1))
        self.decoder=nn.Sequential(nn.Conv2d(28,16,3,padding=1),nn.SiLU(),nn.Conv2d(16,3,1))
        nn.init.zeros_(self.decoder[-1].weight)
        nn.init.zeros_(self.decoder[-1].bias)

    @staticmethod
    def warp(x,grid):
        return F.grid_sample(x,grid.permute(0,2,3,1),padding_mode='border',align_corners=False)

    def baseline(self,x,a):
        return self.warp(x,self.grids[a])

    def sampling_grid(self,x,a,context,z):
        flow=self.decoder(torch.cat((context,z),1))
        flow=F.interpolate(flow,size=x.shape[-2:],mode='bilinear',align_corners=False)
        forward=(a==2).view(-1,1,1,1)
        # Infer apparent inverse depth from the RGB features during translation.
        inv_depth=(flow[:,0:1].clamp(-3.,1.9)).exp()/7.
        radial=self.uv*(1/7.-inv_depth)*self.forward_m*forward
        offset=flow[:,1:].tanh()*self.pixel*(.35+2*forward)
        return self.grids[a]+radial+offset

    def decode(self,x,a,context,z):
        return self.warp(x,self.sampling_grid(x,a,context,z))

    def context_features(self,x,a):
        thumb=F.avg_pool2d(x,4)
        xy=F.avg_pool2d(self.uv,4).expand(len(x),-1,-1,-1)
        actions=F.one_hot(a,3).to(x.dtype)[:,:,None,None].expand(-1,-1,*thumb.shape[-2:])
        return self.context(torch.cat((thumb,xy,actions),1))

    def forward(self,x,a,target=None):
        ctx=self.context_features(x,a)
        pm,pl=self.prior(ctx).chunk(2,1)
        pred=self.decode(x,a,ctx,pm)
        if target is None:
            return pred
        qm,ql=self.posterior(torch.cat((ctx,F.avg_pool2d(target,4)),1)).chunk(2,1)
        ql,pl=ql.clamp(-8,5),pl.clamp(-8,5)
        sample=qm+torch.randn_like(qm)*(.5*ql).exp()
        rec=self.decode(x,a,ctx,sample)
        kl=.5*(pl-ql+(ql.exp()+(qm-pm).square())/pl.exp()-1).mean()
        return pred,rec,kl
