"""
BACnet MS/TP Protocol Analyzer for Saleae Logic 2
Decodes BACnet MS/TP frames from serial/RS-485 communication
"""

from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame
from enum import Enum

# BACnet MS/TP Frame Types
class FrameType(Enum):
    TOKEN = 0x00
    POLL_FOR_MASTER = 0x01
    REPLY_TO_POLL_FOR_MASTER = 0x02
    TEST_REQUEST = 0x03
    TEST_RESPONSE = 0x04
    BACNET_DATA_EXPECTING_REPLY = 0x05
    BACNET_DATA_NOT_EXPECTING_REPLY = 0x06
    REPLY_POSTPONED = 0x07
    # Extended frame types (COBS encoded)
    BACNET_EXTENDED_DATA_EXPECTING_REPLY = 0x20
    BACNET_EXTENDED_DATA_NOT_EXPECTING_REPLY = 0x21

class Hla(HighLevelAnalyzer):
    """High Level Analyzer for BACnet MS/TP Protocol"""

    # Result types with display formatting - this format is required by the API
    result_types = {
        'error': {
            'format': 'Error: {{data.error}}'
        },
        'token': {
            'format': 'Token: {{data.source}} -> {{data.dest}}'
        },
        'poll_for_master': {
            'format': 'Poll for Master: {{data.source}} -> {{data.dest}}'
        },
        'reply_to_poll': {
            'format': 'Reply to Poll: {{data.source}} -> {{data.dest}}'
        },
        'test_request': {
            'format': 'Test Request: {{data.source}} -> {{data.dest}}'
        },
        'test_response': {
            'format': 'Test Response: {{data.source}} -> {{data.dest}}'
        },
        'bacnet_data': {
            'format': 'BACnet Data: {{data.source}} -> {{data.dest}}, {{data.expecting_reply}}, Length: {{data.length}}'
        },
        'reply_postponed': {
            'format': 'Reply Postponed: {{data.source}} -> {{data.dest}}'
        },
        'frame_summary': {
            'format': '{{data.frame_type}}: Src={{data.source}}, Dst={{data.dest}}, Len={{data.length}}, CRC={{data.crc_status}}'
        }
    }

    def __init__(self):
        """Initialize the analyzer"""
        # Frame parsing state
        self.frame_buffer = []
        self.parsing_state = 'idle'
        self.current_frame = {}
        self.byte_count = 0

        # CRC tables
        self.crc8_table = self._init_crc8_table()
        self.crc16_table = self._init_crc16_table()

        # Default settings
        self.validate_crc = True
        self.show_raw_data = False

    def decode(self, frame):
        """
        Process incoming serial data frame
        Expected input format from Async Serial analyzer
        """
        # The frame object from Async Serial has these attributes:
        # frame.type - should be 'data' for normal bytes
        # frame.data - dictionary with 'data' key containing the byte value
        # frame.start_time - start time of the byte
        # frame.end_time - end time of the byte

        # Only process data frames (not errors, etc.)
        if frame.type != 'data':
            return None

        # Extract the byte value from the data dictionary
        if 'data' in frame.data:
            byte_data = frame.data['data']

            # Convert to integer if needed
            if isinstance(byte_data, bytes):
                byte_value = byte_data[0]
            elif isinstance(byte_data, list):
                byte_value = byte_data[0]
            elif isinstance(byte_data, str):
                # If it's a hex string like '\x55'
                byte_value = ord(byte_data) if len(byte_data) == 1 else int(byte_data, 16)
            else:
                byte_value = int(byte_data)

            # Process byte through state machine
            result = self._process_byte(byte_value, frame.start_time, frame.end_time)
            if result:
                return result

        return None

    def _process_byte(self, byte, start_time, end_time):
        """Process a single byte through the MS/TP state machine"""

        # State machine for frame parsing
        if self.parsing_state == 'idle':
            # Looking for preamble start (0x55)
            if byte == 0x55:
                self.parsing_state = 'preamble_55'
                self.frame_buffer = [byte]
                self.current_frame = {'start_time': start_time}

        elif self.parsing_state == 'preamble_55':
            # Looking for preamble second byte (0xFF)
            if byte == 0xFF:
                self.parsing_state = 'frame_type'
                self.frame_buffer.append(byte)
            elif byte == 0x55:
                # Another 0x55, stay in this state
                self.frame_buffer = [byte]
                self.current_frame = {'start_time': start_time}
            else:
                # Invalid preamble, reset
                self.parsing_state = 'idle'
                self.frame_buffer = []
                self.current_frame = {}

        elif self.parsing_state == 'frame_type':
            # Frame type byte
            self.frame_buffer.append(byte)
            self.current_frame['frame_type'] = byte
            self.parsing_state = 'dest_addr'

        elif self.parsing_state == 'dest_addr':
            # Destination address
            self.frame_buffer.append(byte)
            self.current_frame['dest_addr'] = byte
            self.parsing_state = 'src_addr'

        elif self.parsing_state == 'src_addr':
            # Source address
            self.frame_buffer.append(byte)
            self.current_frame['src_addr'] = byte
            self.parsing_state = 'length_msb'

        elif self.parsing_state == 'length_msb':
            # Length MSB
            self.frame_buffer.append(byte)
            self.current_frame['length_msb'] = byte
            self.parsing_state = 'length_lsb'

        elif self.parsing_state == 'length_lsb':
            # Length LSB
            self.frame_buffer.append(byte)
            self.current_frame['length_lsb'] = byte
            self.current_frame['data_length'] = (self.current_frame['length_msb'] << 8) | byte
            self.parsing_state = 'header_crc'

        elif self.parsing_state == 'header_crc':
            # Header CRC
            self.frame_buffer.append(byte)
            self.current_frame['header_crc'] = byte

            # Validate header CRC if enabled
            if self.validate_crc:
                calculated_crc = self._calculate_header_crc()
                self.current_frame['header_crc_valid'] = (calculated_crc == byte)

            # Check if we have data
            if self.current_frame['data_length'] > 0:
                self.parsing_state = 'data'
                self.current_frame['data'] = []
                self.byte_count = 0
            else:
                # No data, frame complete
                self.current_frame['end_time'] = end_time
                result = self._create_frame_output()

                # Reset state for next frame
                self.parsing_state = 'idle'
                self.frame_buffer = []
                self.current_frame = {}

                return result

        elif self.parsing_state == 'data':
            # Data bytes
            self.frame_buffer.append(byte)
            self.current_frame['data'].append(byte)
            self.byte_count += 1

            if self.byte_count >= self.current_frame['data_length']:
                self.parsing_state = 'data_crc_lsb'

        elif self.parsing_state == 'data_crc_lsb':
            # Data CRC LSB
            self.frame_buffer.append(byte)
            self.current_frame['data_crc_lsb'] = byte
            self.parsing_state = 'data_crc_msb'

        elif self.parsing_state == 'data_crc_msb':
            # Data CRC MSB
            self.frame_buffer.append(byte)
            self.current_frame['data_crc_msb'] = byte
            self.current_frame['data_crc'] = (byte << 8) | self.current_frame['data_crc_lsb']

            # Validate data CRC if enabled
            if self.validate_crc and self.current_frame['data_length'] > 0:
                calculated_crc = self._calculate_data_crc()
                self.current_frame['data_crc_valid'] = (calculated_crc == self.current_frame['data_crc'])

            # Frame complete
            self.current_frame['end_time'] = end_time
            result = self._create_frame_output()

            # Reset for next frame
            self.parsing_state = 'idle'
            self.frame_buffer = []
            self.current_frame = {}

            return result

        return None

    def _create_frame_output(self):
        """Create the output frame based on frame type"""
        frame_type = self.current_frame.get('frame_type', 0)

        # Determine frame type name
        try:
            frame_type_enum = FrameType(frame_type)
            frame_type_name = frame_type_enum.name
        except ValueError:
            frame_type_name = f"Unknown (0x{frame_type:02X})"

        # Base frame data
        frame_data = {
            'source': f"0x{self.current_frame.get('src_addr', 0):02X}",
            'dest': f"0x{self.current_frame.get('dest_addr', 0):02X}",
            'length': self.current_frame.get('data_length', 0),
            'frame_type': frame_type_name
        }

        # Add CRC status if validation is enabled
        if self.validate_crc:
            crc_status = "OK"
            if not self.current_frame.get('header_crc_valid', True):
                crc_status = "Header CRC Error"
            elif self.current_frame.get('data_length', 0) > 0 and not self.current_frame.get('data_crc_valid', True):
                crc_status = "Data CRC Error"
            frame_data['crc_status'] = crc_status
        else:
            frame_data['crc_status'] = "Not Checked"

        # Add raw data if requested
        if self.show_raw_data and 'data' in self.current_frame:
            frame_data['raw_data'] = ' '.join([f"{b:02X}" for b in self.current_frame['data']])

        # Determine the result type based on frame type
        if frame_type == FrameType.TOKEN.value:
            result_type = 'token'
        elif frame_type == FrameType.POLL_FOR_MASTER.value:
            result_type = 'poll_for_master'
        elif frame_type == FrameType.REPLY_TO_POLL_FOR_MASTER.value:
            result_type = 'reply_to_poll'
        elif frame_type == FrameType.TEST_REQUEST.value:
            result_type = 'test_request'
        elif frame_type == FrameType.TEST_RESPONSE.value:
            result_type = 'test_response'
        elif frame_type in [FrameType.BACNET_DATA_EXPECTING_REPLY.value,
                           FrameType.BACNET_DATA_NOT_EXPECTING_REPLY.value,
                           FrameType.BACNET_EXTENDED_DATA_EXPECTING_REPLY.value,
                           FrameType.BACNET_EXTENDED_DATA_NOT_EXPECTING_REPLY.value]:
            result_type = 'bacnet_data'
            frame_data['expecting_reply'] = frame_type in [FrameType.BACNET_DATA_EXPECTING_REPLY.value,
                                                           FrameType.BACNET_EXTENDED_DATA_EXPECTING_REPLY.value]
        elif frame_type == FrameType.REPLY_POSTPONED.value:
            result_type = 'reply_postponed'
        else:
            result_type = 'frame_summary'

        # Ensure valid timestamps
        start = self.current_frame.get('start_time', 0)
        end = self.current_frame.get('end_time', start + 0.000001)

        # Make sure end is after start
        if end <= start:
            end = start + 0.000001

        return AnalyzerFrame(
            result_type,
            start,
            end,
            frame_data
        )

    def _calculate_header_crc(self):
        """Calculate CRC8 for header bytes"""
        # Header CRC covers frame type, dest, src, and length fields
        crc = 0xFF

        # Process frame type through length fields (bytes 2-6 of frame buffer)
        for i in range(2, 7):
            if i < len(self.frame_buffer):
                crc = self.crc8_table[crc ^ self.frame_buffer[i]]

        return crc ^ 0xFF

    def _calculate_data_crc(self):
        """Calculate CRC16 for data bytes"""
        crc = 0xFFFF

        if 'data' in self.current_frame:
            for byte in self.current_frame['data']:
                crc = (crc >> 8) ^ self.crc16_table[(crc ^ byte) & 0xFF]

        return crc ^ 0xFFFF

    def _init_crc8_table(self):
        """Initialize CRC8 lookup table for header CRC"""
        table = []
        for i in range(256):
            crc = i
            for j in range(8):
                if crc & 0x80:
                    crc = ((crc << 1) ^ 0x07) & 0xFF
                else:
                    crc = (crc << 1) & 0xFF
            table.append(crc)
        return table

    def _init_crc16_table(self):
        """Initialize CRC16 lookup table for data CRC"""
        table = []
        for i in range(256):
            crc = 0
            c = i
            for j in range(8):
                if (crc ^ c) & 0x0001:
                    crc = (crc >> 1) ^ 0x8408
                else:
                    crc = crc >> 1
                c = c >> 1
            table.append(crc)
        return table