# Independent migration reviews

These seven migrations merged. The registry keeps the tested revisions of each dependency.

- [LeanDiracDerivation](https://github.com/gpartin/LeanDiracDerivation/pull/84)
- [C19FieldSectors](https://github.com/gpartin/C19FieldSectors/pull/4)
- [LeanGaugeDerivation](https://github.com/gpartin/LeanGaugeDerivation/pull/1)
- [LeanLorentzInvariance](https://github.com/gpartin/LeanLorentzInvariance/pull/8)
- [LeanMetricDerivation](https://github.com/gpartin/LeanMetricDerivation/pull/1)
- [LeanSchrodingerDerivation](https://github.com/gpartin/LeanSchrodingerDerivation/pull/7)
- [LeanRedShiftDerivation](https://github.com/gpartin/LeanRedShiftDerivation/pull/18)

Klein-Gordon already used the shared toolchain. The workspace comparison
keeps the standalone Dark Energy release immutable. No distribution or
LeanPool review is part of these pull requests.

## Compatibility repairs

- [C19FieldSectors #5](https://github.com/gpartin/C19FieldSectors/pull/5) restores three historical imports.
- [LeanLorentzInvariance #9](https://github.com/gpartin/LeanLorentzInvariance/pull/9) explicitly imports the gravity definitions clients previously received through Maxwell.

The workspace pins both repair commits. See the [comparison and duplicate review](audit/README.md).
