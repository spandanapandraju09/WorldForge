import { useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Atom,
  Box,
  Compass,
  Cpu,
  Gamepad2,
  ImagePlus,
  Info,
  Layers,
  MousePointerClick,
  Radio,
  Rocket,
  SlidersHorizontal,
  Sparkles,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Button from '../components/Button';
import HeroWorldCanvas from '../components/HeroWorldCanvas';

const CORE_FEATURES = [
  {
    title: 'Action-Conditioned Simulation',
    description:
      'Every movement and interaction command is captured as a structured control signal, conditioning how the simulated world state evolves step by step.',
    icon: SlidersHorizontal,
    tag: 'Control Conditioning',
    pastel: 'lavender',
  },
  {
    title: 'Dynamic World Generation',
    description:
      'Designed around an Action-Conditioned Diffusion Transformer and Causal VAE pipeline to synthesize spatially coherent future environment frames.',
    icon: Sparkles,
    tag: 'DiT + Causal VAE',
    pastel: 'pink',
  },
  {
    title: 'Interactive Environment',
    description:
      'Turn any static starting snapshot into a responsive workspace controlled directly via WASD movement, object interaction, and simulation state toggles.',
    icon: MousePointerClick,
    tag: 'WASD + E + Space',
    pastel: 'blue',
  },
  {
    title: 'Real-Time Exploration',
    description:
      'Navigate, pause, reset, and compare initial vs. simulated world states inside a responsive low-latency control center built for iterative experiments.',
    icon: Compass,
    tag: 'Live Telemetry',
    pastel: 'mint',
  },
];

const HOW_IT_WORKS_STEPS = [
  {
    number: '01',
    title: 'Upload an environment',
    description:
      'Drop in a PNG, JPG, or WEBP snapshot to define your starting world state, or launch directly with our built-in sample scene.',
    icon: ImagePlus,
    pastel: 'pink',
  },
  {
    number: '02',
    title: 'Perform actions',
    description:
      'Steer and interact inside the workspace using keyboard shortcuts (W, A, S, D, E, Space) or clickable control pads.',
    icon: Gamepad2,
    pastel: 'lavender',
  },
  {
    number: '03',
    title: 'Explore generated results',
    description:
      'Monitor frame progression, review the live action timeline, and inspect initial vs. future world states side by side.',
    icon: Compass,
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
 * WorldForge Landing Page — bright pastel AI startup homepage featuring Hero,
 * interactive simulation preview, Features, How It Works, Architecture, and CTA.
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

  const scrollToSection = (sectionId) => {
    const el = document.getElementById(sectionId);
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
                  ACTION-CONDITIONED WORLD MODEL SIMULATOR
                </span>
              </div>

              <h1 className="wf-hero__title">
                Shape Worlds.{' '}
                <span className="wf-hero__title-accent">Simulate Actions.</span>{' '}
                Explore Possibilities.
              </h1>

              <p className="wf-hero__subtitle">
                WorldForge turns a single static scene into an interactive simulated environment.
                Define movement and interaction commands, preview spatial state transitions, and
                explore how action-conditioned generative AI models future worlds.
              </p>

              <div className="wf-hero__cta">
                <Button variant="primary" size="lg" onClick={() => navigate('/upload')}>
                  <Rocket size={18} aria-hidden="true" />
                  Launch Simulator
                </Button>
                <Button variant="secondary" size="lg" onClick={() => scrollToSection('how-it-works')}>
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

        {/* Features Section */}
        <section id="features" className="wf-section">
          <div className="wf-container">
            <div className="wf-section__header wf-section__header--center">
              <p className="wf-section__kicker">Core Capabilities</p>
              <h2 className="wf-section__title">Designed for Controllable World Simulation</h2>
              <p className="wf-section__desc">
                A unified frontend workspace crafted to pair intuitive user controls with upcoming
                generative world-model inference.
              </p>
            </div>

            <div className="wf-features-grid">
              {CORE_FEATURES.map((feature) => {
                const Icon = feature.icon;
                return (
                  <article key={feature.title} className={`wf-card wf-feature-card wf-feature-card--${feature.pastel}`}>
                    <div className="wf-feature-card__top">
                      <div className={`wf-feature-card__icon wf-feature-card__icon--${feature.pastel}`} aria-hidden="true">
                        <Icon size={21} />
                      </div>
                      <span className="wf-badge wf-badge--lavender" style={{ fontSize: '0.68rem' }}>
                        {feature.tag}
                      </span>
                    </div>
                    <h3 className="wf-feature-card__title">{feature.title}</h3>
                    <p className="wf-feature-card__desc">{feature.description}</p>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        {/* How It Works Section */}
        <section id="how-it-works" className="wf-section wf-section--alt">
          <div className="wf-container">
            <div className="wf-section__header wf-section__header--center">
              <p className="wf-section__kicker">Workflow Pipeline</p>
              <h2 className="wf-section__title">How WorldForge Works</h2>
              <p className="wf-section__desc">
                Go from a static image to an interactive action-driven simulation workflow in three
                simple steps.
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
                      <span className="wf-step-card__num">Step {step.number}</span>
                    </div>
                    <h3 className="wf-step-card__title">{step.title}</h3>
                    <p className="wf-step-card__body">{step.description}</p>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        {/* Technology / Architecture Section */}
        <section id="about" className="wf-section">
          <div className="wf-container">
            <div className="wf-section__header">
              <p className="wf-section__kicker">System Architecture</p>
              <h2 className="wf-section__title">Technology Stack</h2>
              <p className="wf-section__desc">
                Combining a responsive React simulation interface with an action-conditioned
                generative AI pipeline.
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
                <strong>Simulation Scope Note:</strong> This frontend release provides the complete
                interactive workspace, environment uploader, and action controls using local demo
                state. Live AI frame generation (DiT, Causal VAE, and WebRTC) connects in upcoming
                milestones.
              </span>
            </div>
          </div>
        </section>

        {/* Call To Action Section */}
        <section className="wf-section wf-cta-wrap">
          <div className="wf-container">
            <div className="wf-cta-banner">
              <div className="wf-cta-banner__content">
                <span className="wf-badge wf-badge--pink">START EXPLORING</span>
                <h2 className="wf-cta-banner__title">
                  Ready to Initialize Your First Interactive World?
                </h2>
                <p className="wf-cta-banner__desc">
                  Upload any environment image to set your starting state, or jump directly into the
                  dashboard to test WASD + E controls and compare simulation states.
                </p>
                <div className="wf-cta-banner__actions">
                  <Button variant="primary" size="lg" onClick={() => navigate('/upload')}>
                    <ImagePlus size={18} aria-hidden="true" />
                    Upload Environment
                  </Button>
                  <Button variant="secondary" size="lg" onClick={() => navigate('/dashboard')}>
                    Open Simulator Demo
                    <ArrowRight size={17} aria-hidden="true" />
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
