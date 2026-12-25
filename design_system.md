---
name: "CropCare AI Design System"
description: "Nature-inspired, high-contrast, farmer-friendly agricultural design system for CropCare AI across desktop web and mobile."
---

## Overview

CropCare AI – Smart Farming, Healthy Crops is a multilingual, AI-powered crop disease detection and farm advisory platform built for farmers with varying levels of technical comfort. The visual language is **Modern + Natural + Minimal + Farmer-Friendly**: warm, sun-lit organic surfaces, unmistakable deep-green primary actions, generous touch targets, and clear visual hierarchy. Every screen prioritizes scannability, plain language, and calm confidence—pairing realistic crop photography and clear leaf/crop iconography with spacious, uncluttered layouts.

## Colors

The palette draws directly from healthy fields and warm daylight. Deep forest green (`primary-dark-green`, `#087A38`) anchors primary actions and active navigation with crisp white text. Fresh leaf green (`fresh-green`, `#20B653`) provides energetic accents, progress indicators, and healthy status cues. Soft botanical tints (`light-green`, `#EAF6E9`) and warm cream (`warm-cream`, `#FFFDF5`) frame cards and conversational surfaces over a calm field-mist background (`background`, `#F2F5F0`).

- **Primary Dark Green (`#087A38`):** Primary buttons, active navigation states, key brand badges. Always pair with `#FFFFFF` text.
- **Fresh Green (`#20B653`):** Accent borders, healthy crop indicators, voice/send highlights. Pair with dark forest text (`#002108`) if text sits on it.
- **Light Green (`#EAF6E9`):** Highlighted cards, selected language/crop states, AI assistant message bubbles.
- **Warm Cream (`#FFFDF5`):** Primary card surfaces and elevated content panels.
- **Background (`#F2F5F0`):** Global application canvas.
- **Text (`#26352A`):** Primary body and heading copy for high-contrast readability outdoors.

```yaml
colors:
  primary-dark-green: "#087A38"
  on-primary-dark-green: "#FFFFFF"
  fresh-green: "#20B653"
  on-fresh-green: "#002108"
  light-green: "#EAF6E9"
  on-light-green: "#003916"
  warm-cream: "#FFFDF5"
  on-warm-cream: "#26352A"
  background: "#F2F5F0"
  on-background: "#26352A"
  text-main: "#26352A"
  white: "#FFFFFF"
  primary: "#087A38"
  on-primary: "#FFFFFF"
  primary-container: "#EAF6E9"
  on-primary-container: "#003916"
  secondary: "#006E2C"
  on-secondary: "#FFFFFF"
  secondary-container: "#D5E7D7"
  on-secondary-container: "#101F15"
  surface: "#FFFDF5"
  on-surface: "#26352A"
  surface-container-low: "#F2F5F0"
  surface-container: "#EAF6E9"
  surface-container-high: "#D5E7D7"
  on-surface-variant: "#3F493F"
  outline: "#849587"
  outline-variant: "#BECABC"
  error: "#B91C1C"
  on-error: "#FFFFFF"
  error-container: "#FFEDEA"
  on-error-container: "#690005"
  warning: "#B56100"
  on-warning: "#060606"
  warning-container: "#FFEDE3"
  on-warning-container: "#4D2600"
```

## Typography

**Instrument Sans** brings clean, friendly geometric clarity to headings and navigation labels, while **Alata** delivers open, highly legible body copy suited for multilingual reading and outdoor screens. **Source Code Pro** is reserved for confidence percentages, timestamps, and diagnostic codes.

```yaml
typography:
  display-lg:
    fontFamily: "Instrument Sans"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Instrument Sans"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Instrument Sans"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Instrument Sans"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: 0px
  headline-sm:
    fontFamily: "Instrument Sans"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Alata"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-md:
    fontFamily: "Alata"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Alata"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.25px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop web frames use a **260px fixed left sidebar** paired with a fluid main workspace (`max-w-6xl` content container, 12-column CSS Grid) over `#F2F5F0` background. Mobile frames use a **single-column 390px layout** with a compact top bar and a persistent bottom navigation bar (`Home`, `AI Chat`, `History`, `Settings`). All spacing follows an 8px rhythm with 4px half-steps so cards, buttons, and form controls align cleanly with generous touch targets (minimum 48px height for primary actions).

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **tonal surface layering** (`background` -> `warm-cream` / `white` -> `light-green`) paired with soft hairline borders (`outline-variant`) and subtle, diffused green-tinted shadows (`shadow-sm`) on interactive cards and floating composer bars. Heavy drop shadows and glassmorphism blurs are avoided so screens remain crisp in bright outdoor sunlight.

## Shapes

Generous, friendly rounded corners echo natural leaf curves: `12px` default on buttons and inputs, `16px–20px` on cards and chat bubbles, and `full` pills on status badges, language tags, and audio playback controls.

```yaml
rounded:
  sm: 6px
  DEFAULT: 12px
  md: 16px
  lg: 20px
  xl: 28px
  full: 9999px
```

## Motion & Micro-interaction

Interactions feel calm, grounded, and immediate. Buttons and cards respond within 120ms using subtle opacity and scale transitions; drawers and panels enter over 240ms with a decelerating curve. Nothing loops decoratively.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Warm, encouraging, plain-spoken, and practical. Avoid technical jargon like "neural inference" or "payload"; say "Checked your leaf photo" or "Clearer photo needed".
- **Capitalisation:** Sentence case for body text and tips; concise Title Case for navigation items, crop names, and primary buttons (`Ask CropCare AI`, `Add Crop`, `Listen to Explanation`).
- **Multilingual readiness:** Keep labels short and scannable so English, Telugu, Hindi, Tamil, and Kannada translations fit comfortably without wrapping.
- **Clarity in uncertainty:** When AI confidence is low, explicitly ask the farmer for a clearer, well-lit close-up photo rather than guessing.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
