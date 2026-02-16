# Changelog

All notable changes to the Air Canvas project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-16

### Added
- Initial release of Air Canvas
- Real-time hand tracking using MediaPipe
- Multiple gesture recognition:
  - Drawing gesture (index finger up)
  - Selection gesture (two fingers up)
  - Eraser gesture (closed fist)
  - Clear canvas gesture (open palm for 2 seconds)
- Drawing features:
  - 7-color palette (Red, Green, Blue, Yellow, White, Magenta, Orange)
  - Adjustable brush size (2-20px)
  - Position smoothing for stable lines
  - Eraser tool with circular cursor
- User interface:
  - Interactive color palette bar
  - On-screen instructions panel
  - FPS counter
  - Mode indicators
  - Progress bar for clear gesture
- Keyboard controls:
  - 's' to save drawing
  - 'q' to quit
  - 'l' to toggle landmark display
  - '+/-' to adjust brush size
  - 'c' to clear canvas
- Save functionality (PNG format)
- Mirror mode for natural interaction
- Performance monitoring
- Comprehensive error handling

### Documentation
- Complete README.md with usage guide
- SETUP_GUIDE.md for platform-specific installation
- QUICKSTART.md for rapid onboarding
- PROJECT_SUMMARY.md with project overview
- Academic report (24-page PDF)
- Inline code documentation
- System test script
- Customization examples

### Technical
- Python 3.8+ support
- Cross-platform compatibility (Windows, macOS, Linux)
- Modular architecture
- Clean code with type hints
- MIT License

## [Unreleased]

### Planned for v1.1.0
- [ ] Undo/redo functionality
- [ ] Shape detection and auto-correction
- [ ] Additional brush types (spray, marker, pencil)
- [ ] Background templates
- [ ] Multi-format export (SVG, PDF)
- [ ] Gesture customization settings
- [ ] Performance profiling mode

### Planned for v1.2.0
- [ ] Multi-hand support
- [ ] Collaborative drawing mode
- [ ] Recording and playback
- [ ] Custom gesture training
- [ ] Plugin system

### Planned for v2.0.0
- [ ] 3D drawing capability
- [ ] Mobile app version
- [ ] Web-based interface
- [ ] AI-powered features
- [ ] Cloud storage integration

## Version History

### Version Numbering
- **Major**: Significant changes, breaking API changes
- **Minor**: New features, backwards compatible
- **Patch**: Bug fixes, minor improvements

### Release Notes Format
Each release includes:
- **Added**: New features
- **Changed**: Changes to existing features
- **Deprecated**: Features to be removed
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security improvements

---

## Release Dates

- v1.0.0: February 16, 2026 - Initial Release

## Contributors

- Your Name - Initial work

## Support

For issues and feature requests, please use the GitHub issue tracker.

---

**Note**: This is a living document that will be updated with each release.
