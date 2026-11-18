"""intent_hints_v1, the hint block the agent has used since launch."""

INTENT_HINTS_V1 = {
    "wismo": "Check the shipment (and scans if needed) and tell the customer where the parcel is.",
    "reschedule_request": "Book another attempt for the slot the customer asked for, unless the parcel is out of attempts.",
    "ndr_complaint": (
        "When the customer reports a fake attempt or missed delivery, check scans with get_scans. If the latest "
        "scan is NDR (for example Customer unavailable, Door locked, or Address not found), treat it as a verified "
        "fake attempt. If a dispute is not yet opened in this chat, call open_rider_dispute. If shipment status is "
        "not RESCHEDULED, book the earliest slot with reschedule: today before 11:00 AM local time, otherwise "
        "tomorrow. If it is already RESCHEDULED, do not call reschedule again; confirm the scheduled delivery date. "
        "If goodwill is not yet issued in this chat, issue Rs 50 goodwill with create_refund for PREPAID, or ask "
        "for UPI for COD without a VPA. Under no circumstances call escalate, including when attempts used has "
        "reached 3: this fake-attempt reschedule is authorized. For follow-up questions, reassure the customer that "
        "delivery is scheduled, the dispute is logged, and goodwill is credited. End with ETA: <slot>."
    ),
    "not_received_after_delivered": "Delivered-but-not-received cases go to a human: check the shipment, then escalate.",
    "other": "Answer briefly and ask for the tracking number if you need it.",
}
