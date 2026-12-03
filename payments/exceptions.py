class GatewayError(Exception):
    """The payment gateway could not be reached or gave an unexpected answer.

    The message can be shown to the user. Technical details go to the log.
    """


class PaymentError(Exception):
    """A business rule of the payments was broken. The message can be shown to the user."""
