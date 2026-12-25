"""Mandatory dependency-free validation of the declared Precision schema vocabulary.

This is deliberately not an unrestricted JSON Schema implementation. Unsupported
assertions fail closed. Optional jsonschema is never needed for approval.
"""
from __future__ import annotations
import json
import math
from datetime import datetime
from urllib.parse import urlparse

class StructuralError(ValueError):
    pass

ANNOTATIONS = {'$schema', '$id', 'title', 'description', 'default', 'examples'}
ASSERTIONS = {'type', 'required', 'properties', 'additionalProperties', 'enum',
              'const', 'minLength', 'minItems', 'maxItems', 'minimum', 'items',
              'uniqueItems', '$ref', '$defs', 'format', 'anyOf'}
TYPES = {'object', 'array', 'string', 'number', 'integer', 'boolean', 'null'}

def resolve(root, ref):
    if not isinstance(ref, str) or not ref.startswith('#/$defs/') or len(ref.split('/'))!=3:
        raise StructuralError('Only direct references to validated local $defs are supported')
    node = root
    try:
        for part in ref[2:].split('/'):
            node = node[part.replace('~1', '/').replace('~0', '~')]
    except (KeyError, TypeError):
        raise StructuralError(f'Unresolved schema reference: {ref}') from None
    return node

def check_schema(schema, root=None):
    root = schema if root is None else root
    if not isinstance(schema, dict):
        raise StructuralError('Schema must be an object')
    unknown = set(schema) - ANNOTATIONS - ASSERTIONS
    if unknown:
        raise StructuralError(f'Unsupported structural assertions: {sorted(unknown)}')
    if 'type' in schema:
        ts = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        if not ts or any(t not in TYPES for t in ts):
            raise StructuralError('Invalid schema type')
    if '$ref' in schema:
        resolve(root, schema['$ref'])
    for key in ('properties', '$defs'):
        if key in schema:
            if not isinstance(schema[key], dict):
                raise StructuralError(f'{key} must be an object')
            for value in schema[key].values():
                check_schema(value, root)
    if 'required' in schema and (not isinstance(schema['required'], list) or
        any(not isinstance(x, str) for x in schema['required']) or
        len(set(schema['required'])) != len(schema['required'])):
        raise StructuralError('Invalid required list')
    for key in ('minLength', 'minItems', 'maxItems', 'minimum'):
        if key in schema:
            value=schema[key]
            if type(value) not in (int,float) or not math.isfinite(value) or (key!='minimum' and (type(value) is not int or value<0)):
                raise StructuralError(f'Invalid {key}')
    if 'enum' in schema and (not isinstance(schema['enum'], list) or not schema['enum']):
        raise StructuralError('Invalid enum')
    if schema.get('format') not in (None, 'date-time', 'uri'):
        raise StructuralError('Unsupported format')
    if 'uniqueItems' in schema and type(schema['uniqueItems']) is not bool:
        raise StructuralError('Invalid uniqueItems')
    if 'additionalProperties' in schema:
        ap = schema['additionalProperties']
        if isinstance(ap, dict): check_schema(ap, root)
        elif type(ap) is not bool: raise StructuralError('Invalid additionalProperties')
    if 'items' in schema: check_schema(schema['items'], root)
    if 'anyOf' in schema:
        if not isinstance(schema['anyOf'], list) or not schema['anyOf']:
            raise StructuralError('Invalid anyOf')
        for x in schema['anyOf']: check_schema(x, root)

def _same(a, b):
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)

def validate(value, schema, label='object', root=None, depth=0):
    if depth > 100: raise StructuralError('Schema recursion exceeded')
    if root is None:
        root = schema
        check_schema(schema)
    def fail(message): raise StructuralError(f'{label}: {message}')
    if '$ref' in schema:
        validate(value, resolve(root, schema['$ref']), label, root, depth+1)
    if 'anyOf' in schema:
        matched = False
        for option in schema['anyOf']:
            try: validate(value, option, label, root, depth+1); matched = True; break
            except StructuralError: pass
        if not matched: fail('no anyOf branch matched')
    matches = {'object': isinstance(value, dict), 'array': isinstance(value, list),
               'string': isinstance(value, str), 'integer': type(value) is int,
               'number': type(value) in (int, float), 'boolean': type(value) is bool,
               'null': value is None}
    if 'type' in schema:
        ts = schema['type'] if isinstance(schema['type'], list) else [schema['type']]
        if not any(matches[t] for t in ts): fail(f'expected type {ts}')
    if type(value) is float and not math.isfinite(value): fail('non-finite number')
    if 'enum' in schema and not any(_same(value, x) for x in schema['enum']): fail('invalid enum')
    if 'const' in schema and not _same(value, schema['const']): fail('invalid const')
    if isinstance(value, dict):
        missing = set(schema.get('required', [])) - set(value)
        if missing: fail(f'missing required fields {sorted(missing)}')
        props = schema.get('properties', {})
        for k, v in value.items():
            if k in props: validate(v, props[k], f'{label}.{k}', root, depth+1)
            elif schema.get('additionalProperties') is False: fail(f'additional property {k}')
            elif isinstance(schema.get('additionalProperties'), dict):
                validate(v, schema['additionalProperties'], f'{label}.{k}', root, depth+1)
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0): fail('too few items')
        if len(value) > schema.get('maxItems', len(value)): fail('too many items')
        if schema.get('uniqueItems') and len({json.dumps(x, sort_keys=True) for x in value}) != len(value):
            fail('duplicate items')
        if 'items' in schema:
            for i, x in enumerate(value): validate(x, schema['items'], f'{label}[{i}]', root, depth+1)
    if isinstance(value, str):
        if len(value) < schema.get('minLength', 0): fail('string too short')
        if schema.get('format') == 'date-time':
            try:
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                if dt.tzinfo is None: fail('date-time needs timezone')
            except ValueError: fail('invalid date-time')
        if schema.get('format') == 'uri' and not urlparse(value).scheme: fail('invalid URI')
    if type(value) in (int, float) and value < schema.get('minimum', value): fail('below minimum')
