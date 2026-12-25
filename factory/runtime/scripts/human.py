"""Validate recoverable, operation-bound user manifestations from the conversation.

The primary agent applies the existing conversational rule: only a clear grant
for the pending gate is classified as grant. This module checks that declaration,
its recoverable message, exact operation and single consumption; it does not
parse language or authenticate a human through an external component.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

MANIFESTATION_FIELDS = ('id', 'source_ref', 'human_role', 'message',
                        'message_sha256', 'decision', 'operation')

def canonical(value):
    from operation_memo import canonical as memo_canonical
    return memo_canonical(value,_canonical_uncached)

def _canonical_uncached(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')

def verify_authorization(root: Path, manifestation: dict, expected: dict,
                         used_ids: set, used_sources: set, schema=None):
    from structure import validate
    schema = schema or json.loads((root/'runtime/schemas/human-authorization.schema.json').read_text(encoding='utf-8'))
    validate(manifestation, schema, 'human authorization')
    if manifestation['id'] in used_ids: raise ValueError('Human authorization already consumed')
    if manifestation['source_ref'] in used_sources: raise ValueError('Human manifestation already consumed')
    if manifestation['decision'] != 'grant': raise ValueError('Human authorization is not granted')
    if manifestation['human_role'] != 'user': raise ValueError('Human origin requires a user message')
    if manifestation['operation'] != expected: raise ValueError('Human authorization operation/base/scope mismatch')
    if hashlib.sha256(manifestation['message'].encode('utf-8')).hexdigest() != manifestation['message_sha256']:
        raise ValueError('Human message digest mismatch')
    if not manifestation['source_ref'].strip() or not manifestation['message'].strip():
        raise ValueError('Human manifestation not recoverable')
    return manifestation
