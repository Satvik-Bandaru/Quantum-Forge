"""Validate stored experiment envelopes independently of current request models."""
import json
import math


class CorruptRecordError(ValueError):
    """An experiment document or cached summary cannot be read safely."""

    def __init__(self, record_id, field='document', reason='invalid_structure'):
        super().__init__(f'Invalid experiment record {field}.')
        self.record_id = record_id
        self.field = field
        self.reason = reason


def decode_record(raw, record_id, field='document'):
    try:
        document = json.loads(raw)
    except (ValueError, TypeError, RecursionError) as exc:
        raise CorruptRecordError(record_id, field, 'invalid_json') from exc
    return validate_record(document, record_id, field)


def validate_record(document, record_id, field='document'):
    if not isinstance(document, dict):
        raise CorruptRecordError(record_id, field)
    embedded_id = document.get('id')
    status = document.get('status')
    if not isinstance(embedded_id, str) or not embedded_id or not isinstance(status, str) or not status:
        raise CorruptRecordError(record_id, field)
    if embedded_id != record_id:
        raise CorruptRecordError(record_id, field, 'identity_mismatch')
    if 'config' in document and not isinstance(document['config'], dict):
        raise CorruptRecordError(record_id, field)
    result = document.get('result')
    if result is not None and not isinstance(result, dict):
        raise CorruptRecordError(record_id, field)
    for key in ('progress', 'error'):
        value = document.get(key)
        if value is not None and not isinstance(value, str):
            raise CorruptRecordError(record_id, field)
    validate_summary_metadata(document.get('summary'), record_id, field)
    try:
        reason = _json_value_error(document)
    except RecursionError as exc:
        raise CorruptRecordError(record_id, field) from exc
    if reason:
        raise CorruptRecordError(record_id, field, reason)
    return document


def validate_summary_metadata(summary, record_id, field='document'):
    """Check the known values used by History, preserving optional metadata."""
    if summary is None:
        return
    if not isinstance(summary, dict):
        raise CorruptRecordError(record_id, field)
    for key in ('runtime_s', 'qubits', 'depth', 'exact_optimum', 'best_quality'):
        value = summary.get(key)
        if value is None or type(value) is int:
            continue
        if not isinstance(value, float) or not math.isfinite(value):
            raise CorruptRecordError(record_id, field, 'invalid_summary_metadata')
    if 'bell' in summary and not isinstance(summary['bell'], bool):
        raise CorruptRecordError(record_id, field, 'invalid_summary_metadata')


def _json_value_error(value):
    if isinstance(value, float):
        return None if math.isfinite(value) else 'non_finite_number'
    if isinstance(value, str):
        if not value.isascii():
            try:
                value.encode('utf-8')
            except UnicodeEncodeError:
                return 'invalid_string'
        return None
    if isinstance(value, dict):
        for key, item in value.items():
            reason = _json_value_error(key) or _json_value_error(item)
            if reason:
                return reason
    elif isinstance(value, (list, tuple)):
        for item in value:
            reason = _json_value_error(item)
            if reason:
                return reason
    return None
