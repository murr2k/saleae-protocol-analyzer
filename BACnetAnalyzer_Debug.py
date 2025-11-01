"""
Debug version of BACnet MS/TP Protocol Analyzer
This version shows raw bytes to help diagnose issues
"""

from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame

class Hla(HighLevelAnalyzer):
    """Debug HLA for BACnet MS/TP Protocol"""

    # Simple result type to show raw data
    result_types = {
        'debug': {
            'format': 'Byte: {{data.hex}} ({{data.char}}) State: {{data.state}}'
        },
        'frame_found': {
            'format': 'FRAME: Type={{data.type}}, Src={{data.src}}, Dst={{data.dst}}, Len={{data.length}}'
        }
    }

    def __init__(self):
        """Initialize the analyzer"""
        self.state = 'idle'
        self.byte_count = 0
        self.frame_buffer = []

    def decode(self, frame):
        """Process incoming serial data frame"""

        # Only process data frames
        if frame.type != 'data':
            return None

        # Get the byte value
        byte_value = None
        if 'data' in frame.data:
            byte_data = frame.data['data']

            # Convert to integer
            if isinstance(byte_data, int):
                byte_value = byte_data
            elif isinstance(byte_data, bytes):
                byte_value = byte_data[0]
            elif isinstance(byte_data, list):
                byte_value = byte_data[0] if byte_data else 0
            elif isinstance(byte_data, str):
                if len(byte_data) == 1:
                    byte_value = ord(byte_data)
                else:
                    try:
                        byte_value = int(byte_data, 16)
                    except:
                        byte_value = 0
            else:
                byte_value = 0

        if byte_value is None:
            return None

        # Track the byte in our buffer
        self.frame_buffer.append(byte_value)
        self.byte_count += 1

        # Keep only last 20 bytes
        if len(self.frame_buffer) > 20:
            self.frame_buffer = self.frame_buffer[-20:]

        # State machine for detecting preamble
        old_state = self.state

        if self.state == 'idle':
            if byte_value == 0x55:
                self.state = 'found_55'
        elif self.state == 'found_55':
            if byte_value == 0xFF:
                self.state = 'found_preamble'
            elif byte_value == 0x55:
                self.state = 'found_55'  # Stay in this state
            else:
                self.state = 'idle'
        elif self.state == 'found_preamble':
            # We found a preamble, report it and go back to idle
            self.state = 'idle'

            # Get the last 8 bytes as a potential frame header
            if len(self.frame_buffer) >= 8:
                header = self.frame_buffer[-8:]
                return AnalyzerFrame(
                    'frame_found',
                    frame.start_time,
                    frame.end_time,
                    {
                        'type': f'0x{header[2]:02X}',
                        'dst': f'0x{header[3]:02X}',
                        'src': f'0x{header[4]:02X}',
                        'length': (header[5] << 8) | header[6]
                    }
                )

        # Show the byte for debugging
        char = chr(byte_value) if 32 <= byte_value < 127 else '.'

        return AnalyzerFrame(
            'debug',
            frame.start_time,
            frame.end_time,
            {
                'hex': f'0x{byte_value:02X}',
                'char': char,
                'state': self.state
            }
        )