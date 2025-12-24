from django.test import SimpleTestCase
from django.dispatch import Signal
from core.events import safe_receiver
import logging

# Define test signal
test_signal = Signal()

class SignalIsolationTest(SimpleTestCase):
    def test_broken_listener_does_not_stop_others(self):
        # 1. Register a broken listener
        @safe_receiver(test_signal)
        def broken_listener(sender, **kwargs):
            raise Exception("I am broken!")

        # 2. Register a working listener
        results = []
        @safe_receiver(test_signal)
        def working_listener(sender, **kwargs):
            results.append("success")

        # 3. Fire signal
        # We need to capture logs to ensure the error was logged but execution continued
        with self.assertLogs('core.events', level='ERROR') as cm:
            test_signal.send(sender=self)
        
        # 4. Assert working listener ran
        self.assertEqual(results, ["success"])
        
        # 5. Assert error was logged
        self.assertTrue(any("I am broken!" in o for o in cm.output))
