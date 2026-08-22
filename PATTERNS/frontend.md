# PATTERNS/frontend.md — Frontend Design & Architecture

## 1. Aesthetic: Guildhall Classical Pattern
- **Typography**: Strictly use serif typography (e.g., Cormorant for display, Lora for body text) across the platform.
- **Rhythm**: Rely on exact typographic rhythms (base leading units) rather than arbitrary spacing.
- **Columns**: Use hairline-parted columns (`1px` divider rules) for content blocks to mimic classical print layouts.
- **Accents**: Use the primary accent color strictly for single "counted" moments (e.g., one active element, one numeral). Base color is gold/gilt.

## 2. Imagery & 3D
- **Tipped-in Plates**: Treat standard images as archival plates with matte backgrounds. Do not use generic full-bleed imagery unless specified in the spec.
- **React Three Fiber**: 3D interactions must complement the classical aesthetic, adding depth without distracting from the typography.

## 3. Tooling
- **Framework**: Next.js App Router.
- **Styling**: Tailwind CSS, heavily utilizing defined design tokens from `styles.css`.
- **State**: Zustand for global client-side state.
