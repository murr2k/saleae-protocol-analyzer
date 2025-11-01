# Installation Guide for BACnet MS/TP Analyzer

## Prerequisites

- Saleae Logic 2 software version 2.4.0 or later
- Logic 2 Automation Server running (for testing)

## Installation Steps

### Method 1: Load as Local Extension

1. Open Saleae Logic 2 application
2. Click on the Extensions button (puzzle piece icon) in the right sidebar
3. Click the "+" button in the upper right corner
4. Select "Load Existing Extension..."
5. Navigate to `C:\Users\murr2\projects\saleae-protocol-analyzer`
6. Select the `extension.json` file
7. The BACnet MS/TP analyzer should now appear in your list of available analyzers

### Method 2: Manual Installation

1. Copy the entire `saleae-protocol-analyzer` folder to:
   - Windows: `%USERPROFILE%\Documents\Saleae\Extensions`
   - macOS: `~/Documents/Saleae/Extensions`
   - Linux: `~/Documents/Saleae/Extensions`

2. Restart Logic 2 software
3. The analyzer should automatically appear in the list

## Using the Analyzer

### Step 1: Capture Serial Data

1. Connect your logic analyzer to the RS-485 bus:
   - Channel for Data+ (A) signal
   - Channel for Data- (B) signal (optional)
   - Ground connection

2. Configure capture settings:
   - Sample rate: At least 10x your baud rate
   - For 38400 baud: Use 500 kS/s or higher
   - Capture duration as needed

### Step 2: Add Async Serial Analyzer

1. Click the "+" next to Analyzers
2. Select "Async Serial"
3. Configure:
   - Input Channel: Select your data channel
   - Bit Rate: Match your BACnet network (9600, 19200, 38400, or 76800)
   - Data Bits: 8
   - Parity: None
   - Stop Bits: 1

### Step 3: Add BACnet MS/TP Analyzer

1. Click the "+" next to Analyzers
2. Select "BACnet MS/TP" (under Extensions)
3. Configure:
   - Input: Select the Async Serial analyzer
   - Settings:
     - Validate CRC: Enable to check frame integrity
     - Show Raw Data: Enable to see hex data in output
     - Decode BACnet APDU: Enable for application layer decoding (future feature)

## Verifying Installation

### Quick Test

1. Run the test script to verify the analyzer logic:
   ```bash
   cd C:\Users\murr2\projects\saleae-protocol-analyzer
   python test_bacnet.py
   ```

2. If tests pass, the analyzer core is working correctly

### Live Testing

1. Generate test traffic using a BACnet MS/TP device or simulator
2. Capture the traffic with Logic 2
3. Apply the analyzers as described above
4. Verify you see decoded frames like:
   - `Token: 0x00 -> 0x01`
   - `BACnet Data: 0x01 -> 0x02, Length: 25`
   - `Poll for Master: 0x00 -> 0x05`

## Troubleshooting

### Analyzer Not Appearing

- Ensure `extension.json` is valid JSON
- Check Logic 2 console for errors (View → Developer Tools)
- Verify file paths are correct
- Try restarting Logic 2

### No Frames Detected

- Verify Async Serial analyzer is detecting bytes
- Check baud rate matches your network
- Ensure proper signal levels (RS-485 requires differential signals)
- Try disabling CRC validation temporarily

### CRC Errors

- Common causes:
  - Signal integrity issues
  - Incorrect baud rate
  - Noise on the line
  - Missing termination resistors

### Debug Mode

To enable debug output:
1. Open Developer Tools (View → Developer Tools)
2. Check Console tab for any error messages
3. Add debug prints to `BACnetAnalyzer.py` if needed

## Network Configuration

### Typical BACnet MS/TP Settings

- **Baud Rates**: 9600, 19200, 38400, 76800 bps
- **Data Format**: 8 data bits, no parity, 1 stop bit (8N1)
- **Max Devices**: 127 with repeater, 64 without
- **Cable Length**: Maximum 1200m (4000 ft) at lower baud rates
- **Termination**: 120Ω resistors at each end of the bus

### RS-485 Wiring

```
Device 1 ----+---- Device 2 ----+---- Device 3
    A+       |        A+        |        A+
    B-       |        B-        |        B-
    GND      |        GND       |        GND
             |                  |
          120Ω               120Ω
     (termination)      (termination)
```

## Support

For issues or questions:
1. Check the test output: `python test_bacnet.py`
2. Review the README.md for protocol details
3. Inspect captured data with Async Serial first
4. Verify your BACnet network configuration