# Research questions across C19 repositories

Reviewed 20 repositories. The register tracks **23 open questions** and **60 possible extensions**.

Open marks a tracked question or a stated next step. Extension marks a question suggested by the limits of a result. Neither label commits the author to a research program. A negative result can settle a question. Check the linked assumptions before reuse.

Links record the reviewed revisions. The [live workflow](https://github.com/gpartin/C19Workspace/actions/workflows/discovery.yml) searches current public branches, including additional owner questions in research-needs.json. Matches require review. To revise this list, edit [the catalog](research/catalog.json) and run `python -m research.inventory`.

| Repository | Open | Extensions |
|---|---:|---:|
| [C19Core](#c19core) | 0 | 0 |
| [C19FieldSectors](#c19fieldsectors) | 0 | 1 |
| [LeanDarkEnergyDerivation](#leandarkenergyderivation) | 1 | 4 |
| [LeanDarkMatterDerivation](#leandarkmatterderivation) | 6 | 6 |
| [LeanDiracDerivation](#leandiracderivation) | 1 | 8 |
| [LeanGaugeDerivation](#leangaugederivation) | 1 | 4 |
| [LeanGravityDerivation](#leangravityderivation) | 1 | 3 |
| [LeanHiggsSelfCouplingDerivation](#leanhiggsselfcouplingderivation) | 0 | 0 |
| [LeanKleinGordonDerivation](#leankleingordonderivation) | 1 | 6 |
| [LeanKleinGordonLax](#leankleingordonlax) | 0 | 0 |
| [LeanKleinGordonPalomar](#leankleingordonpalomar) | 0 | 0 |
| [LeanLensingDerivation](#leanlensingderivation) | 10 | 1 |
| [LeanLorentzInvariance](#leanlorentzinvariance) | 0 | 5 |
| [LeanMaxwellDerivation](#leanmaxwellderivation) | 0 | 6 |
| [LeanMetricDerivation](#leanmetricderivation) | 0 | 4 |
| [LeanRedShiftDerivation](#leanredshiftderivation) | 0 | 5 |
| [LeanRedShiftPalomar](#leanredshiftpalomar) | 0 | 0 |
| [leanrhdetivation](#leanrhdetivation) | 2 | 2 |
| [LeanSchrodingerDerivation](#leanschrodingerderivation) | 0 | 5 |
| [LeanSchrodingerPalomar](#leanschrodingerpalomar) | 0 | 0 |

## C19Core

[Reviewed revision edc4d5907](https://github.com/gpartin/C19Core/tree/edc4d59074486ad276a240424a91db78acee6cb8)

Shared definitions and results. Applications are indexed with the derivation that needs them.

## C19FieldSectors

[Reviewed revision 3e9f781b3](https://github.com/gpartin/C19FieldSectors/tree/3e9f781b37f6a937cfb42485d315f9dc7d0ee862)

Integration example. See the Dirac, Maxwell and Gravity repositories for individual sector results.

- [FIELD-JOINT](https://github.com/gpartin/C19FieldSectors/blob/3e9f781b37f6a937cfb42485d315f9dc7d0ee862/results/stage2/THREE_SECTORS.md) · Extension · **Which sector readouts can coexist on one nontrivial preparation?** Respect the obstruction for the tested data. Separate launches do not establish coexistence.

## LeanDarkEnergyDerivation

[Reviewed revision 73db6ea3b](https://github.com/gpartin/LeanDarkEnergyDerivation/tree/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6)

- [DE-SHIFT](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6/README.md) · Open · **Does a sustained Maxwell carrier redshift relative to material clocks?** A finite pulse phase comparison does not establish sustained optical frequency change.

- [DE-COSMOLOGY](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6/README.md) · Extension · **Which large-scale cosmological observables would distinguish this mechanism?** Obtain independently calibrated predictions before comparison to observations.

- [DE-FRACTIONS](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6/README.md) · Extension · **Can internal observations select the matter and vacuum fractions without supplying the ratio?** Distinguish counting directions and conditional inference from dynamical selection.

- [DE-RANGE](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6/README.md) · Extension · **Does the finite pulse result extend to large distances and changing apparent acceleration?** Control the distance and frequency readouts together over a family of separations.

- [DE-RECEIVER](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/73db6ea3b9c780cd033b687035e1cc6f7b4d5ef6/README.md) · Extension · **Can a receiver using only the material field resolve the shift?** Derive the timing signal from accessible field data with a local reference.

## LeanDarkMatterDerivation

[Reviewed revision 6e72565d5](https://github.com/gpartin/LeanDarkMatterDerivation/tree/6e72565d5a38cbeaca9dd5982748ff7f70b381cc)

- [DM-ANGLE](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/SURPLUS.md) · Open · **Does a residual chi dent yield an outgoing deflection beyond a matched source control?** Transfer from three first-contact trials to escaping radiation. Keep the same preparation and distinguish the optical and energy measurements.

- [DM-BULK](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Open · **Does the main escaping pulse keep an inward excess after separation?** Track the captured fraction, exchange and remaining matter on both histories.

- [DM-DETECT](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Open · **Can separated material detectors measure a calibrated surplus angle?** Compare outgoing directions and the matter calibration under fixed-scale refinement.

- [DM-HALO](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Open · **Can a lasting halo be inferred beyond the demonstrated transient?** Establish a sustained regional profile and its operational signature.

- [DM-LAYER3](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V2_STAGES.md) · Open · **Does the original one-site clock estimate exceed the actual energy at layer three?** Use that exact history. The collective comparison and later layer-37 witness use different data.

- [DM-PERSIST](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/README.md) · Open · **Can a maintained matter distribution sustain a positive regional surplus and inward acceleration?** A finite compact launch has a no-floor obstruction. Need a common evolving history with sustained loading.

- [DM-CLOCK](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/CLOCK_INFERENCE.md) · Extension · **How robust is the inferred excess to kinetic changes and timing error?** Bound the estimator uncertainty on a changing background.

- [DM-CONTROL](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/RELOADING.md) · Extension · **Can a dynamical ordinary-matter control isolate the excess during replenishment?** Track transfer and residual energy on matched preparations.

- [DM-REGION](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/STAGE2_SIGNAL.md) · Extension · **How does the finite dent measurement scale at fixed physical resolution?** Construct an internal measurement and control its continuum error for the stated spatial profile.

- [DM-RESIDUAL](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/POINT_LAUNCH.md) · Extension · **Which late responses survive after a localized disturbance clears the region?** Separate local recovery from energy returning through neighboring bonds.

- [DM-TRAIN](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/SUBSEQUENT.md) · Extension · **Do later pulses on a common history show a consistent excess?** Handle overlap and probe backreaction beyond isolated delays.

- [DM-WIDTH](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/RECOVERY_SCALE.md) · Extension · **How does recovery vary across intermediate depression widths?** Determine the range of any scaling law under matched preparations.

## LeanDiracDerivation

[Reviewed revision 048ad50be](https://github.com/gpartin/LeanDiracDerivation/tree/048ad50bef8cf21e2ed0ba891741978e5773aac0)

- [DIRAC-LOCAL](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/README.md) · Open · **Can the free electron sector be realized by nonlinear localized transport?** Identify a common action and prove localization and source-free transport beyond linearization.

- [DIRAC-COPY](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **Can native dynamics distinguish the two rank-four sectors?** Derive a selection or demonstrate operational equivalence without dropping a copy.

- [DIRAC-COUPLING](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **What interaction would make the free modes electrically charged?** Connect the free sector to an independently measured and normalized source.

- [DIRAC-DATA](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **Which general initial data converge to free Dirac evolution on a fixed time interval?** Control reconstruction and high-frequency errors in the declared scaling regime.

- [DIRAC-EXCHANGE](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **Do two excitations exhibit fermionic exchange and exclusion?** One-particle spin data leave the many-particle rule undetermined.

- [DIRAC-FRAME](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/PROOF_CHAIN.md) · Extension · **Does a varying native orientation produce a physical frame connection?** Derive the orientation choice and distinguish changes of basis from interactions.

- [DIRAC-MAGNETIC](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **What magnetic moment and anomaly would a probe measure?** Derive the response to applied fields and separate leading and higher-order terms.

- [DIRAC-STABILITY](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **If localized data exist, do they remain stable in free motion?** Control deformation and energy loss for the coupled fields.

- [DIRAC-UNITS](https://github.com/gpartin/LeanDiracDerivation/blob/048ad50bef8cf21e2ed0ba891741978e5773aac0/docs/CLAIMS.md) · Extension · **Can the absolute mass scale be predicted independently?** Identify an independent scale and an experimental test without using the electron mass as its own prediction.

## LeanGaugeDerivation

[Reviewed revision a9a868ee7](https://github.com/gpartin/LeanGaugeDerivation/tree/a9a868ee7a49285af2ce17a9f0ef033fce7096a0)

- [GAUGE-CHARGE](https://github.com/gpartin/LeanGaugeDerivation/blob/a9a868ee7a49285af2ce17a9f0ef033fce7096a0/README.md) · Open · **Can the phase current be identified with physical electric charge?** Derive the operational coupling and a material detector response.

- [GAUGE-BOUNDARY](https://github.com/gpartin/LeanGaugeDerivation/blob/a9a868ee7a49285af2ce17a9f0ef033fce7096a0/NOETHER.md) · Extension · **Can a region support nonzero net charge with compensating boundary flux?** Account for the zero total divergence on a periodic domain.

- [GAUGE-CURRENT](https://github.com/gpartin/LeanGaugeDerivation/blob/a9a868ee7a49285af2ce17a9f0ef033fce7096a0/NOETHER.md) · Extension · **When can the measured source agree with the phase current?** Respect the conjugation counterexample. Identify admissible data or an independently justified readout.

- [GAUGE-LINK](https://github.com/gpartin/LeanGaugeDerivation/blob/a9a868ee7a49285af2ce17a9f0ef033fce7096a0/DYNAMICS.md) · Extension · **Can link interactions be recovered from the two native fields?** Distinguish an independent link model from a derived observable of the original action.

- [GAUGE-SOURCE](https://github.com/gpartin/LeanGaugeDerivation/blob/a9a868ee7a49285af2ce17a9f0ef033fce7096a0/FACE_FIELDS.md) · Extension · **Which contributions to the face source are due to moving matter?** Separate the signal that survives with zero matter before claiming a sourced field law.

## LeanGravityDerivation

[Reviewed revision 0872d33db](https://github.com/gpartin/LeanGravityDerivation/tree/0872d33dbe997411b4640e3de76908e18e0d1e1b)

- [GR-MOTION](https://github.com/gpartin/LeanGravityDerivation/blob/0872d33dbe997411b4640e3de76908e18e0d1e1b/README.md) · Open · **Does the inverse-distance clock response imply orbital acceleration of a freely moving probe?** Connect the static estimator to a dynamical trajectory in calibrated internal units.

- [GR-FIELD](https://github.com/gpartin/LeanGravityDerivation/blob/0872d33dbe997411b4640e3de76908e18e0d1e1b/README.md) · Extension · **Which dynamical field equation describes the inferred geometry beyond the static limit?** Derive the time-dependent source law and its domain before a relativistic identification.

- [GR-MASS](https://github.com/gpartin/LeanGravityDerivation/blob/0872d33dbe997411b4640e3de76908e18e0d1e1b/README.md) · Extension · **Does the source mass inferred with clocks agree with independently measured inertia?** Use a common calibration for the source, probe and inverse-distance limit.

- [GR-TWO](https://github.com/gpartin/LeanGravityDerivation/blob/0872d33dbe997411b4640e3de76908e18e0d1e1b/README.md) · Extension · **Can two live bodies generate and respond to each other's field?** Derive mutual acceleration including backreaction rather than a prescribed source.

## LeanHiggsSelfCouplingDerivation

[Reviewed revision 451d833f6](https://github.com/gpartin/LeanHiggsSelfCouplingDerivation/tree/451d833f671b8da36f9ec0a478998ca0e468c33c)

Placeholder. No published proof or research plan to index.

## LeanKleinGordonDerivation

[Reviewed revision 5b8ef2049](https://github.com/gpartin/LeanKleinGordonDerivation/tree/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad)

- [KG-DATA](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/README.md) · Open · **Can transverse long-wave convergence be extended to arbitrary initial data?** Control the remainder beyond the currently scoped mode families.

- [KG-BRANCH](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **Which other background branches carry propagating modes?** Account for the zero-background control and compare the Maxwell branch assumptions.

- [KG-NONLINEAR](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **For how long do nonlinear trajectories shadow the transverse limit?** Bound backreaction as amplitude and spacing change.

- [KG-OBSERVE](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **Can material clocks and rulers calibrate this dispersion relation?** Derive an operational scale independent of coordinate units.

- [KG-QUANTA](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **Can these classical modes be given an interacting quantum particle interpretation?** Supply the quantization and observable rules separately from the wave equation.

- [KG-RECONSTRUCT](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **How does lattice reconstruction converge at fixed physical resolution?** Supply interpolation and time-uniform error estimates beyond individual modes.

- [KG-STAR](https://github.com/gpartin/LeanKleinGordonDerivation/blob/5b8ef2049de051de1cc1fd6b3923d59c04eb6bad/docs/CLAIM_BOUNDARY.md) · Extension · **Does the shared finite action specialize to this incident-star variation?** Check the C19Core definitions and multiplicities before adding a bridge.

## LeanKleinGordonLax

[Reviewed revision d216e639e](https://github.com/gpartin/LeanKleinGordonLax/tree/d216e639e4f9dfec6806c2cd64fab5bd2a0722c0)

Submission copy. Follow LeanKleinGordonDerivation for questions.

## LeanKleinGordonPalomar

[Reviewed revision 957ed546c](https://github.com/gpartin/LeanKleinGordonPalomar/tree/957ed546c7d6de1c88dc82eb6ce85d9c3124ee9d)

Submission copy. Follow LeanKleinGordonDerivation for questions.

## LeanLensingDerivation

[Reviewed revision a68cf38ca](https://github.com/gpartin/LeanLensingDerivation/tree/a68cf38ca3828ce098abd86531d625df909d4758)

- [LENS-BOUND](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Open · **Can the perturbation bounds be made uniform through late times?** Ensure that the measurement aperture retains a nonvanishing fraction.

- [LENS-DETECT](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Open · **Can separated internal detectors recover an outgoing direction?** Derive readings from the surviving packet and account for losses.

- [LENS-FLUX](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/ACCUMULATION.md) · Open · **What fixes the sign of the cumulative turn when all outgoing energy is included?** Control the forward denominator and the later contributions.

- [LENS-FORWARD](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Open · **Is total forward transmission positive and finite for the actual pulse?** Prove the denominator bound independently of a transverse sign test.

- [LENS-INTERFACE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/LENSING.md) · Open · **What transmission and reflection follow at a substrate interface?** Derive the interface conditions in the chosen branch.

- [LENS-PASSAGE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/PASSAGE.md) · Open · **When is the main signal clear of the interaction region?** Control support and tails beyond first passage.

- [LENS-REFERENCE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/RED_TEAM.md) · Open · **Are the local force and centered displacement costs summable over all times on the two-plane reference?** Bound the zero-source history first, then the source differences or their signed cancellation.

- [LENS-REFINE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Open · **Does transported packet energy converge to the phase prediction on the occupied history?** Control update error, mode conversion and concentration jointly.

- [LENS-RETURN](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Open · **How much of the outgoing signal can return through a finite aperture?** Control missed energy and return flow before interpreting a far-field angle.

- [LENS-TURN](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Open · **What is the final inward turn of the escaping carrier?** Prove survival of transported signal and a uniform outgoing bound. A local impulse alone is insufficient.

- [LENS-WAKE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/WAKE.md) · Extension · **How does the wake affect subsequent signals on one history?** Separate residual source response from the first signal's backreaction.

## LeanLorentzInvariance

[Reviewed revision 8c0168da2](https://github.com/gpartin/LeanLorentzInvariance/tree/8c0168da2a701d08319b22479d9c6154c29e561b)

- [LORENTZ-CLASS](https://github.com/gpartin/LeanLorentzInvariance/blob/8c0168da2a701d08319b22479d9c6154c29e561b/docs/Stage7.md) · Extension · **What is the largest class of observables with the stated covariance?** Give explicit inclusion criteria consistent with finite-lattice obstructions.

- [LORENTZ-DATA](https://github.com/gpartin/LeanLorentzInvariance/blob/8c0168da2a701d08319b22479d9c6154c29e561b/docs/Stage7.md) · Extension · **Do finite-region measurements converge for more general data?** Control boundary effects and reconstruction at fixed physical scales.

- [LORENTZ-INTERACTION](https://github.com/gpartin/LeanLorentzInvariance/blob/8c0168da2a701d08319b22479d9c6154c29e561b/docs/Stage7.md) · Extension · **Do interacting clocks and rulers transform consistently?** Prove covariance of their measured ratios including backreaction.

- [LORENTZ-MOVING](https://github.com/gpartin/LeanLorentzInvariance/blob/8c0168da2a701d08319b22479d9c6154c29e561b/docs/Stage6.md) · Extension · **Can freely moving sources and receivers implement the timing protocol?** Derive emission, detection and tail errors from material fields.

- [LORENTZ-PROBE](https://github.com/gpartin/LeanLorentzInvariance/blob/8c0168da2a701d08319b22479d9c6154c29e561b/docs/Stage3.md) · Extension · **Can an inhabitant excite and detect the excluded modes?** Construct an internal preparation and readout with adequate resolution.

## LeanMaxwellDerivation

[Reviewed revision d4ab557b3](https://github.com/gpartin/LeanMaxwellDerivation/tree/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2)

- [MAX-BALANCE](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **When do the radiation energy and momentum agree with native conservation laws?** Compare the measured flux with action currents and the finite-step energy balance.

- [MAX-CHARGE](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **Can charged matter generate the measured field and respond to it?** Compare the Gauge source and current definitions on the same branch.

- [MAX-MEDIUM](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **How does radiation propagate on varying live backgrounds?** Bound mode conversion and reciprocal response along the trajectory.

- [MAX-PACKETS](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **Which arbitrary packet superpositions obey the four field equations?** Control cross terms, data constraints and convergence beyond prepared modes.

- [MAX-SELECT](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **What selects the prepared radiation modes and face readout?** Determine whether selection or uniqueness follows from the dynamics.

- [MAX-UNITS](https://github.com/gpartin/LeanMaxwellDerivation/blob/d4ab557b3198b0dcfeecaeae29c3d7bf5f3066e2/RADIATION.md) · Extension · **Can internal standards determine the measured propagation speed and field units?** Separate lattice normalization from an independent physical calibration.

## LeanMetricDerivation

[Reviewed revision ed19e2fac](https://github.com/gpartin/LeanMetricDerivation/tree/ed19e2fac148b7965cc1a0b5616c5c2bb2269afa)

- [METRIC-DETECT](https://github.com/gpartin/LeanMetricDerivation/blob/ed19e2fac148b7965cc1a0b5616c5c2bb2269afa/DERIVATION.md) · Extension · **Can a material detector realize the ranging protocol?** Derive the observed events and clock readings on the same preparation.

- [METRIC-PACKET](https://github.com/gpartin/LeanMetricDerivation/blob/ed19e2fac148b7965cc1a0b5616c5c2bb2269afa/DERIVATION.md) · Extension · **Does the metric readout survive finite boundaries and nonlinear packet evolution?** Control the mode reconstruction and packet limit.

- [METRIC-SYNC](https://github.com/gpartin/LeanMetricDerivation/blob/ed19e2fac148b7965cc1a0b5616c5c2bb2269afa/REVIEW.md) · Extension · **What justifies isotropic ranging and reciprocal one-way travel times?** Separate synchronization conventions from measured round trips.

- [METRIC-UNIVERSAL](https://github.com/gpartin/LeanMetricDerivation/blob/ed19e2fac148b7965cc1a0b5616c5c2bb2269afa/README.md) · Extension · **Do different signals and freely moving massive probes infer one metric?** Compare branches and derive probe paths rather than assigning geodesics.

## LeanRedShiftDerivation

[Reviewed revision 2b9842f1b](https://github.com/gpartin/LeanRedShiftDerivation/tree/2b9842f1bd321231dc2a561df3aa7c76b695800d)

- [RS-ACTION](https://github.com/gpartin/LeanRedShiftDerivation/blob/2b9842f1bd321231dc2a561df3aa7c76b695800d/docs/CLAIMS.md) · Extension · **Does the complete action variation reproduce the executable clock update?** Check the precise action version and normalization before reusing C19Core.

- [RS-CALIBRATION](https://github.com/gpartin/LeanRedShiftDerivation/blob/2b9842f1bd321231dc2a561df3aa7c76b695800d/docs/CLAIMS.md) · Extension · **Can independent physical units yield a quantitative gravitational redshift prediction?** Fix time and length scales and specify the regime of comparison to relativity.

- [RS-POTENTIAL](https://github.com/gpartin/LeanRedShiftDerivation/blob/2b9842f1bd321231dc2a561df3aa7c76b695800d/docs/CLAIMS.md) · Extension · **Does measured source energy generate the needed terrestrial potential difference?** Derive both clock environments from the source.

- [RS-SOURCE](https://github.com/gpartin/LeanRedShiftDerivation/blob/2b9842f1bd321231dc2a561df3aa7c76b695800d/docs/CLAIMS.md) · Extension · **Can a freely evolving source form and maintain the reference signal?** Control source stability and release without a held emitter.

- [RS-TRAVEL](https://github.com/gpartin/LeanRedShiftDerivation/blob/2b9842f1bd321231dc2a561df3aa7c76b695800d/docs/CLAIMS.md) · Extension · **Does a released wave retain the predicted frequency on arrival?** Account for propagation, mode selection and detector response.

## LeanRedShiftPalomar

[Reviewed revision 1fda57dee](https://github.com/gpartin/LeanRedShiftPalomar/tree/1fda57deeec99a6e467da0694e282efa4c5382bb)

Submission copy. Follow LeanRedShiftDerivation for questions.

## leanrhdetivation

[Reviewed revision 03fc0704e](https://github.com/gpartin/leanrhdetivation/tree/03fc0704e7e024985036788ef97f327de2b4f4d6)

Separate arithmetic project. Its questions do not assert a physical result.

- [RH-LAYERS](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Open · **Can a nontrivial three-layer relation improve the divisibility estimate?** Exclude the unrestricted axis equivalence and include the construction cost.

- [RH-RATE](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/README.md) · Open · **Can C19 directional sampling reduce an arithmetic proof obligation?** A divisibility rate comparison alone does not establish the target theorem.

- [RH-COST](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Extension · **Does the route simplify the final proof relative to a direct argument?** Compare the full dependency and proof cost at the same endpoint.

- [RH-GLOBAL](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Extension · **Does a local gain transfer to all heights with compatible reference data?** Prove uniformity and check the final implication independently.

## LeanSchrodingerDerivation

[Reviewed revision f3b3d52aa](https://github.com/gpartin/LeanSchrodingerDerivation/tree/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f)

- [SCH-BORN](https://github.com/gpartin/LeanSchrodingerDerivation/blob/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f/docs/CLAIM_BOUNDARY.md) · Extension · **Can a material detector give a probability interpretation to the wavefunction?** Relate the conserved quantity to measurement statistics and the Born rule.

- [SCH-DIRAC](https://github.com/gpartin/LeanSchrodingerDerivation/blob/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f/docs/CLAIM_BOUNDARY.md) · Extension · **Can the free Dirac result discharge the mass-shell assumption directly?** Match branches, parameters and the limiting procedure.

- [SCH-ERROR](https://github.com/gpartin/LeanSchrodingerDerivation/blob/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f/docs/CLAIM_BOUNDARY.md) · Extension · **How large is the correction for a low-momentum band over finite time?** Control accumulated phase error beyond a single mode.

- [SCH-PACKET](https://github.com/gpartin/LeanSchrodingerDerivation/blob/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f/docs/CLAIM_BOUNDARY.md) · Extension · **Can a general position-space wavefunction be reconstructed from the mode result?** Prove superposition and convergence to the spatial evolution equation.

- [SCH-POTENTIAL](https://github.com/gpartin/LeanSchrodingerDerivation/blob/f3b3d52aa2ef8b1ba14242edd8955649f8db3d9f/docs/CLAIM_BOUNDARY.md) · Extension · **Can an effective potential be derived on a varying substrate?** Control the additional gradient and coupling terms.

## LeanSchrodingerPalomar

[Reviewed revision bb837a7e7](https://github.com/gpartin/LeanSchrodingerPalomar/tree/bb837a7e7d12660704db514091590741db442c11)

Submission copy. Follow LeanSchrodingerDerivation for questions.
