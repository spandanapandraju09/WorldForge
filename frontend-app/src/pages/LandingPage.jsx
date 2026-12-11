import { useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Atom,
  Box,
  Cpu,
  Gamepad2,
  ImagePlus,
  Info,
  Layers,
  Radio,
  Rocket,
  Sparkles,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Button from '../components/Button';
import HeroWorldCanvas from '../components/HeroWorldCanvas';

const HOW_IT_WORKS_STEPS = [
  {
    number: '01',
    title: '01 – Initialize Environment',
    description: 'Upload an image to define your starting world.',
    icon: ImagePlus,
    pastel: 'pink',
  },
  {
    number: '02',
    title: '02 – Define Actions',
    description: 'Control the environment through keyboard actions.',
    icon: Gamepad2,
    pastel: 'lavender',
  },
  {
    number: '03',
    title: '03 – Generate Future Worlds',
    description: 'The AI model predicts and generates future environment frames.',
    icon: Sparkles,
    pastel: 'blue',
  },
];

const PROJECT_TECHNOLOGIES = [
  {
    name: 'React',
    stage: 'Active UI',
    isActive: true,
    icon: Atom,
    description: 'Modular interactive simulation interface, state management, and Canvas HUD.',
  },
  {
    name: 'Action-Conditioned DiT',
    stage: 'Planned Model',
    isActive: false,
    icon: Cpu,
    description: 'Diffusion Transformer architecture conditioned on discrete user action tokens.',
  },
  {
    name: 'Causal VAE',
    stage: 'Planned Encoder',
    isActive: false,
    icon: Layers,
    description: 'Spatiotemporal latent compression preserving temporal causality across frames.',
  },
  {
    name: 'WebRTC',
    stage: 'Planned Stream',
    isActive: false,
    icon: Radio,
    description: 'Low-latency real-time frame streaming channel between inference server and UI.',
  },
  {
    name: 'Generative AI',
    stage: 'Core Research',
    isActive: false,
    icon: Box,
    description: 'Autoregressive next-frame world synthesis driven by continuous agent actions.',
  },
];

/**
 * WorldForge Landing Page presenting the bright pastel AI startup showcase,
 * three-step workflow, technology architecture, and navigation.
 */
export default function LandingPage() {
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (location.hash) {
      const targetId = location.hash.replace('#', '');
      const el = document.getElementById(targetId);
      if (el) {
        setTimeout(() => el.scrollIntoView({ behavior: 'smooth' }), 60);
      }
    }
  }, [location.hash]);

  const scrollToHowItWorks = () => {
    const el = document.getElementById('how-it-works');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="wf-landing wf-page-enter">
      <Navbar />

      <main>
        {/* Hero Section */}
        <section className="wf-hero">
          <div className="wf-hero__blob wf-hero__blob--lavender" aria-hidden="true" />
          <div className="wf-hero__blob wf-hero__blob--pink" aria-hidden="true" />
          <div className="wf-hero__blob wf-hero__blob--blue" aria-hidden="true" />

          <div className="wf-container wf-hero__grid">
            <div>
              <div className="wf-hero__eyebrow">
                <span className="wf-badge wf-badge--lavender">
                  <span className="wf-dot wf-dot--pulse" />
                  GENERATIVE WORLD MODEL SIMULATOR
                </span>
              </div>

              <h1 className="wf-hero__title">
                Shape Worlds.{' '}
                <span className="wf-hero__title-accent">Simulate Actions.</span>{' '}
                Explore Possibilities.
              </h1>

              <p className="wf-hero__subtitle">
                Transform static environments into interactive simulated worlds using
                action-conditioned generative AI.
              </p>

              <div className="wf-hero__cta">
                <Button variant="primary" size="lg" onClick={() => navigate('/upload')}>
                  <Rocket size={18} aria-hidden="true" />
                  Launch Simulator
                </Button>
                <Button variant="secondary" size="lg" onClick={scrollToHowItWorks}>
                  Explore How It Works
                  <ArrowRight size={17} aria-hidden="true" />
                </Button>
              </div>

              <div className="wf-hero__chips">
                <span className="wf-hero__info-pill wf-hero__info-pill--lavender">
                  <Gamepad2 size={14} style={{ color: 'var(--accent-purple)' }} aria-hidden="true" />
                  WASD + E Controls
                </span>
                <span className="wf-hero__info-pill wf-hero__info-pill--pink">
                  <Cpu size={14} style={{ color: 'var(--accent-pink)' }} aria-hidden="true" />
                  Action-Conditioned DiT
                </span>
                <span className="wf-hero__info-pill wf-hero__info-pill--blue">
                  <Sparkles size={14} style={{ color: 'var(--accent-blue)' }} aria-hidden="true" />
                  Interactive Frontend Demo
                </span>
              </div>
            </div>

            <div className="wf-hero__visual">
              <HeroWorldCanvas />
            </div>
          </div>
        </section>

        {/* How It Works Section */}
        <section id="how-it-works" className="wf-section wf-section--alt">
          <div className="wf-container">
            <div className="wf-section__header">
              <p className="wf-section__kicker">Workflow Pipeline</p>
              <h2 className="wf-section__title">How WorldForge Works</h2>
              <p className="wf-section__desc">
                From a single spatial snapshot to a controllable interactive rollout in three clear
                stages.
              </p>
            </div>

            <div className="wf-steps-grid">
              {HOW_IT_WORKS_STEPS.map((step) => {
                const Icon = step.icon;
                return (
                  <article key={step.number} className={`wf-step-card wf-step-card--${step.pastel}`}>
                    <div className="wf-step-card__head">
                      <div className="wf-step-card__icon" aria-hidden="true">
                        <Icon size={22} />
                      </div>
                      <span className="wf-step-card__num">{step.number}</span>
                    </div>
                    <h3 className="wf-step-card__title">{step.title}</h3>
                    <p className="wf-step-card__body">{step.description}</p>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        {/* Technology / About Section */}
        <section id="about" className="wf-section">
          <div className="wf-container">
            <div className="wf-section__header">
              <p className="wf-section__kicker">System Architecture</p>
              <h2 className="wf-section__title">Project Technologies</h2>
              <p className="wf-section__desc">
                The full WorldForge platform combines a reactive web workspace with deep generative
                world-modeling components.
              </p>
            </div>

            <div className="wf-tech-grid">
              {PROJECT_TECHNOLOGIES.map((tech) => {
                const Icon = tech.icon;
                return (
                  <article key={tech.name} className="wf-card wf-tech-card">
                    <div className="wf-tech-card__top">
                      <div className="wf-tech-card__icon" aria-hidden="true">
                        <Icon size={18} />
                      </div>
                      <span
                        className={`wf-tech-card__stage ${tech.isActive ? 'is-active' : ''}`}
                      >
                        {tech.stage}
                      </span>
                    </div>
                    <h3 className="wf-tech-card__name">{tech.name}</h3>
                    <p className="wf-tech-card__desc">{tech.description}</p>
                  </article>
                );
              })}
            </div>

            <div className="wf-tech-note">
              <Info size={18} style={{ color: '#2163A8', flexShrink: 0 }} aria-hidden="true" />
              <span>
                <strong>Week 1 Scope Note:</strong> This release implements the complete interactive
                frontend experience with local simulation controls. Backend inference (Action-Conditioned
                DiT, Causal VAE, and WebRTC streaming) is scheduled for upcoming integration phases.
              </span>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
