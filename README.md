# Day 07: KeyboardOscilloscope 🎹⚡

Final project of Week 1 for Buildcored Orcas. This project turns your keyboard into a polyphonic synthesizer with real-time waveform visualization.

## Overview
Every keypress generates a pure sine wave at a specific musical frequency. When multiple keys are held, the program performs **superposition** — adding the sine waves together to create a complex chord. The white line on the oscilloscope represents the actual signal being sent to your speakers.

## Features
- ✅ **Additive Synthesis**: Real-time signal summation using `numpy`.
- ✅ **Three Octaves**: Full range across keyboard rows Z-M (Low), A-J (Mid), and Q-U (High).
- ✅ **Live Oscilloscope**: Visualizes individual sine waves and their combined superposition.
- ✅ **Interactive UI**: Key indicators highlight active notes and frequencies.

## Tech Stack
- **Python 3**
- **Pygame**: Rendering and key detection.
- **Numpy**: Fast signal processing and wave generation.
- **Sounddevice**: Low-latency audio output.

## Controls
- **Z-M** — Low Octave (C4 - B4)
- **A-J** — Mid Octave (C5 - B5)
- **Q-U** — High Octave (C6 - B6)
- **ESC** — Exit application

## What I Learned
I explored the physics of sound and how DACs (Digital-to-Analog Converters) work. By summing simple sine waves into a single buffer, I can create complex musical textures. This is the fundamental principle behind every speaker and digital instrument.
