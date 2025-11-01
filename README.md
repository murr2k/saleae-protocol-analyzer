# BACnet MS/TP Protocol Analyzer for Saleae Logic 2

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Logic 2](https://img.shields.io/badge/Saleae-Logic%202-blue)](https://www.saleae.com/)
[![BACnet](https://img.shields.io/badge/Protocol-BACnet%20MS%2FTP-green)](http://www.bacnet.org/)

A High Level Analyzer (HLA) extension for Saleae Logic 2 that decodes BACnet MS/TP (Master-Slave/Token-Passing) protocol frames from RS-485 serial communication.

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Protocol Details](#protocol-details)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

## Features

- **Complete MS/TP Frame Decoding**: Supports all standard BACnet MS/TP frame types
- **CRC Validation**: Validates both header (CRC-8) and data (CRC-16) checksums
- **Token Passing Analysis**: Tracks token passing between master nodes
- **Clear Output Format**: Human-readable frame summaries with source/destination addresses
- **Error Detection**: Identifies and reports CRC errors and malformed frames
- **Debug Mode**: Optional debug analyzer for troubleshooting

### Supported Frame Types

| Frame Type | Value | Description |
|------------|-------|-------------|
| Token | 0x00 | Token passing between masters |
| Poll for Master | 0x01 | Discovery of new master nodes |
| Reply to Poll for Master | 0x02 | Response to master poll |
| Test Request | 0x03 | Connection test request |
| Test Response | 0x04 | Connection test response |
| BACnet Data Expecting Reply | 0x05 | Data frame expecting response |
| BACnet Data Not Expecting Reply | 0x06 | Data frame not expecting response |
| Reply Postponed | 0x07 | Postponed reply indication |

## Requirements

- Saleae Logic 2 software (version 2.4.0 or later)
- Logic analyzer hardware supporting serial capture
- RS-485 to logic level converter (if monitoring RS-485 directly)

## Installation

### Quick Install

1. Download or clone this repository:
   ```bash
   git clone https://github.com/murr2k/saleae-protocol-analyzer.git
   ```

2. Open Saleae Logic 2

3. Click the Extensions button (puzzle piece icon) in the right sidebar

4. Click the "+" button and select "Load Existing Extension..."

5. Navigate to the cloned repository folder and select `extension.json`

### Manual Installation

Copy the repository contents to your Saleae Extensions folder:
- **Windows**: `%USERPROFILE%\Documents\Saleae\Extensions\`
- **macOS**: `~/Documents/Saleae/Extensions/`
- **Linux**: `~/Documents/Saleae/Extensions/`

## Usage

### Step 1: Hardware Setup

Connect your logic analyzer to the RS-485 bus:
- Channel → RS-485 A+ (Data+) signal
- Ground → Common ground reference
- Optional: Second channel for B- (Data-) for differential view

### Step 2: Configure Capture

1. Set sample rate to at least 10x your baud rate:
   - 9600 baud → 100 kS/s minimum
   - 38400 baud → 500 kS/s minimum
   - 76800 baud → 1 MS/s minimum

2. Start capture when BACnet traffic is active

### Step 3: Add Analyzers

1. **Add Async Serial Analyzer:**
   - Click "+" next to Analyzers
   - Select "Async Serial"
   - Configure:
     - Input Channel: Your data channel
     - Bit Rate: Your BACnet baud rate (9600, 19200, 38400, or 76800)
     - Data Bits: 8
     - Parity: None
     - Stop Bits: 1

2. **Add BACnet MS/TP Analyzer:**
   - Click "+" next to Analyzers
   - Select "BACnet MS/TP" (under Extensions)
   - Input: Select the Async Serial analyzer

### Step 4: View Results

The analyzer will display decoded frames in real-time:
- `Token: 0x00 -> 0x01` - Token passing
- `BACnet Data: 0x01 -> 0x02, Length: 25` - Data frames
- `Poll for Master: 0x00 -> 0x7F` - Master discovery

## Configuration

The analyzer currently uses default settings optimized for most BACnet networks:
- CRC validation: Enabled
- Raw data display: Disabled

Future versions will support user-configurable settings through the Logic 2 interface.

## Protocol Details

### Frame Format

```
+----------+------------+------+------+--------+------------+------+----------+
| Preamble | Frame Type | Dest | Src  | Length | Header CRC | Data | Data CRC |
+----------+------------+------+------+--------+------------+------+----------+
| 55 FF    | 1 byte     | 1 B  | 1 B  | 2 B    | 1 byte     | N B  | 2 bytes  |
+----------+------------+------+------+--------+------------+------+----------+
```

### Technical Specifications

- **Physical Layer**: EIA-485 (RS-485)
- **Encoding**: NRZ, 8N1 format
- **Baud Rates**: 9600, 19200, 38400, 76800 bps
- **Max Nodes**: 127 (with repeater) or 64 (without)
- **Max Cable Length**: 1200m (4000 ft) at lower baud rates
- **CRC Algorithms**:
  - Header: CRC-8 polynomial 0x07
  - Data: CRC-16 polynomial 0x8408

## Troubleshooting

### No Frames Detected

1. Verify Async Serial analyzer is detecting bytes
2. Check baud rate matches your network
3. Ensure proper signal levels and grounding
4. Try capturing during known traffic periods

### CRC Errors

- Check for proper RS-485 termination (120Ω at each end)
- Verify cable shielding and grounding
- Reduce baud rate if cable length is near maximum
- Check for signal reflections or noise

### Debug Mode

A debug analyzer is included for troubleshooting:
1. Load `extension_debug.json` instead of `extension.json`
2. This shows raw byte values and parser states
3. Useful for diagnosing format issues

## Development

### Project Structure

```
saleae-protocol-analyzer/
├── BACnetAnalyzer.py       # Main analyzer implementation
├── BACnetAnalyzer_Debug.py # Debug version
├── extension.json          # Extension metadata
├── extension_debug.json    # Debug extension metadata
├── test_bacnet.py         # Standalone test suite
├── LICENSE                # MIT license
├── README.md              # This file
├── CHANGELOG.md           # Version history
└── INSTALLATION.md        # Detailed installation guide
```

### Running Tests

```bash
cd saleae-protocol-analyzer
python test_bacnet.py
```

### Building from Source

No build process required - Python files are interpreted directly by Logic 2.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Areas for Contribution

- Additional frame type support
- BACnet APDU layer decoding
- Performance optimizations
- Additional test cases
- Documentation improvements

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Murray Kopit**
GitHub: [@murr2k](https://github.com/murr2k)

## Acknowledgments

- ASHRAE for the BACnet standard specification
- Saleae for the Logic 2 software and HLA framework
- The BACnet community for protocol documentation

## Links

- [Saleae Logic 2](https://www.saleae.com/)
- [BACnet Official Website](http://www.bacnet.org/)
- [ASHRAE Standard 135](https://www.ashrae.org/technical-resources/standards-and-guidelines)