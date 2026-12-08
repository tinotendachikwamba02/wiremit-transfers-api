from decimal import Decimal, ROUND_HALF_UP

MIN_TRANSFER_AMOUNT = Decimal("10.00")
MAX_TRANSFER_AMOUNT = Decimal("1000.00")
FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount: float | int | str | Decimal) -> Decimal:
    """Calculate Wiremit transfer fee (3% of amount, minimum USD 2.00)."""
    dec_amount = Decimal(str(amount))
    if dec_amount < MIN_TRANSFER_AMOUNT or dec_amount > MAX_TRANSFER_AMOUNT:
        raise ValueError("Transfer amount must be between USD 10.00 and USD 1,000.00.")

    raw_fee = dec_amount * FEE_RATE
    effective_fee = raw_fee if raw_fee >= MIN_FEE else MIN_FEE
    return effective_fee.quantize(CENT, rounding=ROUND_HALF_UP)
