"""Packaging/CLI wrapper for the turkey-cbam-exposure model.

No modelling logic lives here — this module only sequences the existing
cleanUp/, features/, and viz/ entry points so `python -m cbam_exposure run`
rebuilds every output and figure. See MODEL_SPEC.md for the model itself.
"""
