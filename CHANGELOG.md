# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2024-11-01

### Added
- Initial release of BACnet MS/TP Protocol Analyzer for Saleae Logic 2
- Complete MS/TP frame parsing state machine
- Support for all standard BACnet MS/TP frame types:
  - Token (0x00)
  - Poll for Master (0x01)
  - Reply to Poll for Master (0x02)
  - Test Request (0x03)
  - Test Response (0x04)
  - BACnet Data Expecting Reply (0x05)
  - BACnet Data Not Expecting Reply (0x06)
  - Reply Postponed (0x07)
- CRC-8 validation for frame headers
- CRC-16 validation for data payloads
- Human-readable frame output with source/destination addresses
- Debug analyzer for troubleshooting byte-level issues
- Comprehensive test suite for validation
- Full documentation including README, INSTALLATION guide, and CHANGELOG
- MIT License

### Technical Features
- Robust preamble detection (0x55 0xFF)
- MSB-first length field processing
- Proper timestamp handling for frame boundaries
- Support for frames with and without data payloads
- Error detection and reporting for malformed frames

### Known Issues
- User-configurable settings not yet exposed in Logic 2 UI (planned for future release)
- BACnet APDU layer decoding not yet implemented
- Extended frame types (COBS encoded) not yet supported

[Unreleased]: https://github.com/murr2k/saleae-protocol-analyzer/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/murr2k/saleae-protocol-analyzer/releases/tag/v1.0.0