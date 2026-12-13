"""Runtime input/output contracts for the five public clinic tools."""
from functools import wraps
from inspect import signature


def matches(value, schema):
    """Strict primitive types, nonempty strings, records and lists."""
    if isinstance(schema, tuple):
        return any(matches(value, option) for option in schema)
    if isinstance(schema, list):
        return isinstance(value, list) and all(matches(v, schema[0]) for v in value)
    if isinstance(schema, dict):
        return (isinstance(value, dict) and value.keys() == schema.keys()
                and all(matches(value[k], s) for k, s in schema.items()))
    if schema is str:
        return isinstance(value, str) and bool(value.strip())
    if schema is int:
        return type(value) is int and value >= 0
    if schema is bool:
        return type(value) is bool
    return type(value) is type(schema) and value == schema


DOCTOR = dict(doctor_id=str, name=str, specialty=str,
              waiting_patients=[str], waiting_count=int, capacity=int)
CONTRACTS = {
    "get_clinic_state": (dict(clinic_id="CLINIC1"),
                         dict(clinic_id="CLINIC1", doctors=[DOCTOR])),
    "estimate_load": (dict(doctor_id=str),
                      dict(doctor_id=str, waiting_count=int, estimated_load_minutes=int)),
    "check_eligibility": (dict(patient_id=str, target_doctor_id=str),
                          dict(patient_id=str, target_doctor_id=str, eligible=bool, reason=str)),
    "reassign_patient": (dict(patient_id=str, target_doctor_id=str),
                         (dict(success=True, patient_id=str, old_doctor_id=str, new_doctor_id=str),
                          dict(success=False, reason=str))),
    "notify_patient": (dict(patient_id=str, message=str),
                       dict(success=True, patient_id=str, message=str, status="simulated")),
}


def validate_result(name, result):
    if not matches(result, CONTRACTS[name][1]):
        raise ValueError(f"{name}: output violates tool contract")


def enforce_contract(method):
    """Validate the public tool signature, inputs and returned result."""
    inputs, _ = CONTRACTS[method.__name__]
    sig = signature(method)
    if list(sig.parameters)[1:] != list(inputs):
        raise RuntimeError(f"{method.__name__}: signature differs from contract")

    @wraps(method)
    def checked(self, *args, **kwargs):
        bound = sig.bind(self, *args, **kwargs)
        for name, schema in inputs.items():
            if not matches(bound.arguments[name], schema):
                raise ValueError(f"{method.__name__}: invalid {name}")
        result = method(self, *args, **kwargs)
        validate_result(method.__name__, result)
        return result
    return checked
