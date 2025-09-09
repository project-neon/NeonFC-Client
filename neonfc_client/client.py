from collections import deque
from typing import Callable, Any
from .protocols.internal.neonfc_pb2 import LogEntry
from .receiver import Receiver
from .error import NoData


class NeonFCClient:
    def __init__(self, address, port):
        self._msg_history = deque(maxlen=100)
        self._last_tracking = None
        self._last_decision = None
        self._gen_callback = None
        self._proto_callback = None
        self._msg_callback = None

        self.receiver_thread = Receiver(address, port, self._parse)

    def start(self):
        self.receiver_thread.start()

    def bind_general_callback(self, callback: Callable[[bytes], Any]):
        self._gen_callback = callback
        return self

    def bind_proto_callback(self, callback: Callable[[LogEntry], Any]):
        self._proto_callback = callback
        return self

    def bind_msg_callback(self, callback: Callable[[str], Any]):
        self._msg_callback = callback
        return self

    def get_tracking(self) -> LogEntry:
        if self._last_tracking:
            return self._last_tracking

        raise NoData("No tracking data received yet")

    def get_decision(self) -> LogEntry:
        if self._last_decision:
            return self._last_decision

        raise NoData("No decision data received yet")

    def get_msg_history(self) -> list[str]:
        return list(self._msg_history)

    def get_last_msg(self) -> str:
        if self._msg_history and self._msg_history[-1]:
            return self._msg_history[-1]

        raise NoData("No text message received yet")

    def _parse_proto(self, data):
        log_entry = LogEntry()
        log_entry.ParseFromString(data)

        if log_entry.tracking:
            self._last_tracking = log_entry

        if log_entry.decision:
            self._last_decision = log_entry

        if self._proto_callback:
            self._proto_callback(log_entry)

    def _parse_text(self, data):
        text_data = data.decode('utf-8')
        self._msg_history.append(text_data)

        if self._msg_callback:
            self._msg_callback(text_data)

    def _parse(self, data: bytes) -> LogEntry:
        self._parse_proto(data)
        return
        try:
           self._parse_proto(data)

        except Exception as e:
            print(e)
            # If sender is sending UTF-8 text (formatted log messages)
            try:
                self._parse_text(data)

            except UnicodeDecodeError:
                print(f"Failed to decode received data: {data}")

        if self._gen_callback and not (self._proto_callback or self._msg_callback):
            self._gen_callback(data)