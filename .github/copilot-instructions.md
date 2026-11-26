# GestiRead AI Coding Instructions

GestiRead is an **accessibility + EdTech + AI** project that bridges communication gaps for deaf and hard-of-hearing learners through real-time sign-to-speech, document translation, and adaptive learning support.

## Project Structure & Architecture

### Core Components
- **Frontend Landing** (`index.html`, `style.css`, `script.js`) - Marketing/project showcase site with scroll-triggered animations and responsive design
- **Translator Module** (`translator.html`) - Real-time gesture recognition interface using MediaPipe Holistic and Web APIs
- **AI Pipeline** (`AI/extract_data.py`) - Data extraction and model training for gesture landmarks using MediaPipe Hands

### Data Flow
1. **Capture**: Webcam captures continuous hand/face/body landmarks via MediaPipe Holistic
2. **Extract**: `extract_data.py` processes images → extracts 21 hand landmarks (x, y, z coordinates per joint) → outputs `landmarks.csv`
3. **Recognize**: Temporal sequence model (Bi-LSTM/Transformer mentioned in docs) processes landmark sequences over time
4. **Output**: Recognized sign → text token mapping → speech synthesis + learning feedback

### Key Dataset
`AI/asl_dataset/` contains organized gesture image folders (0-9, a-z) for training. Extract script processes these into feature vectors.

## Development Patterns

### Frontend Patterns
- **CSS Organization**: CSS custom properties at root level define theme (colors, spacing, shadows, radii) - keep consistent
- **Animation Pattern**: `.reveal` class + IntersectionObserver for scroll-triggered fade-in animations (threshold 0.12)
- **Grid Layouts**: Responsive grids use `grid-template-columns: repeat(3, 1fr)` with media query breakdowns to 1fr
- **Glass Morphism**: Semi-transparent cards with `backdrop-filter: blur()` and subtle gradients throughout

### Python ML Pattern
- MediaPipe initialization with `static_image_mode=True` for dataset processing
- Direct `cv2.imread()` + `mediapipe` processing for each image
- Output: pandas DataFrame with columns `[label, x0, y0, z0, ..., x20, y20, z20]` (21 joints × 3 coords)
- Path handling: Uses absolute Windows paths with raw strings

## Critical Conventions

### Naming & Terminology
- "Sign" / "Gesture" / "Expression" used interchangeably for hand/face movements
- "Landmarks" = normalized 3D coordinates from MediaPipe (0-1 range)
- "Temporal" = motion/sequence intelligence (not just single-frame recognition)
- "ISL/ASL" = Indian/American Sign Language variants in dataset

### File Organization
- HTML/CSS/JS stay in root for web app simplicity
- Python utilities isolated in `/AI/` directory
- Dataset organized by label/class subdirectories (one label per folder)

### No Configuration Files
- No `.env`, no `package.json`, no build process
- Pure HTML5 + Vanilla JS + inline CSS (desktop-first approach)
- Python runs as standalone script with hardcoded paths

## Technical Specifics

### MediaPipe Integration (translator.html)
- Loads from CDN: `@mediapipe/hands`, `@mediapipe/camera_utils`, `@mediapipe/drawing_utils`
- Expected to detect hand poses, draw landmarks on canvas overlay
- Real-time processing: capture frame → detect → recognize → output

### Data Processing (extract_data.py)
- Input: `C:\Users\Ankit Gupta\getsiread\AI\asl_dataset\{label}\{image}.jpg`
- Detection failure handling: prints "No hand detected" / "image is none" - these should trigger logging, not crash
- Output: CSV with 63 feature columns (21 joints × 3 coords) + label column

## Performance Considerations
- **Target Latency**: <120ms end-to-end gesture→speech for smooth classroom interaction
- **Accuracy**: 98.4% gesture recognition benchmark mentioned
- **Device Target**: Camera-enabled laptops/mobile (lightweight deployment)
- **Real-time Constraint**: Temporal models must process frames at ≥15 FPS

## When Adding Features

1. **New Gesture Recognition**: Update `asl_dataset/` folder structure, retrain via `extract_data.py`, update temporal model
2. **New UI Pages**: Follow `index.html` pattern - use `.reveal` animations, grid layouts, glass cards, CSS vars
3. **Document OCR Integration**: Placeholder exists ("Interactive Document Translator") - integrate OCR + NLP pipeline
4. **Speech Synthesis**: Already conceptually present - implement text-to-speech output layer
5. **Testing**: No formal test suite exists - focus on manual webcam testing and dataset validation

## Roadmap Context
- **Phase 1** (Current): Dataset building + gesture model training
- **Phase 2**: OCR + document-to-sign mapping
- **Phase 3**: Institutional pilot testing
- **Phase 4**: Web platform + mobile expansion

## Common Gotchas
- MediaPipe requires proper hand visibility in frame - edge cases (occlusion, fast motion) degrade accuracy
- `extract_data.py` uses absolute paths - update for different machines
- Temporal models need sufficient sequence history (10-30 frames typical) - single-frame models will fail for complex signs
- Website uses modern CSS (grid, backdrop-filter) - test cross-browser compatibility
- No error recovery in current ML pipeline - missing hands crash silently
