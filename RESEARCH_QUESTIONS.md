# Research questions across C19 repositories

Reviewed 20 repositories. The register contains **23 tracked questions** and **60 possible extensions**.

**5 answered in scope, 18 partial, 60 without a reviewed application here.** The categories below describe how each question entered the register. The proof links describe progress on the pinned revisions. An entry without a proof link means the review has no linked application. Search results alone never close an item.

Links record the reviewed revisions. The [live workflow](https://github.com/gpartin/C19Workspace/actions/workflows/discovery.yml) searches current public branches, including additional owner questions in research-needs.json. Matches require review. To revise this list, edit [the catalog](research/catalog.json) and run `python -m research.inventory`.

| Repository | Tracked | Extensions |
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

[Reviewed revision 256162ba4](https://github.com/gpartin/C19Core/tree/256162ba4119650411258c4776638458ad21a481)

Shared definitions and results. Applications are indexed with the derivation that needs them.

## C19FieldSectors

[Reviewed revision c099487f0](https://github.com/gpartin/C19FieldSectors/tree/c099487f0c91faddb242539acdfcc6f17c121903)

Integration example. See the Dirac, Maxwell and Gravity repositories for individual sector results.

- [FIELD-JOINT](https://github.com/gpartin/C19FieldSectors/blob/c099487f0c91faddb242539acdfcc6f17c121903/results/stage2/THREE_SECTORS.md) · Extension · **Which sector readouts can coexist on one nontrivial preparation?**
  Respect the obstruction for the tested data. Separate launches do not establish coexistence.

## LeanDarkEnergyDerivation

[Reviewed revision 578464861](https://github.com/gpartin/LeanDarkEnergyDerivation/tree/5784648612342c54cf701dff215f066fd07ae6b1)

- [DE-SHIFT](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/README.md) · Tracked · **Does a sustained Maxwell carrier redshift relative to material clocks?**
  A finite pulse phase comparison does not establish sustained optical frequency change.

- [DE-COSMOLOGY](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/README.md) · Extension · **Which large-scale cosmological observables would distinguish this mechanism?**
  Obtain independently calibrated predictions before comparison to observations.

- [DE-FRACTIONS](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/README.md) · Extension · **Can internal observations select the matter and vacuum fractions without supplying the ratio?**
  Distinguish counting directions and conditional inference from dynamical selection.

- [DE-RANGE](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/README.md) · Extension · **Does the finite pulse result extend to large distances and changing apparent acceleration?**
  Control the distance and frequency readouts together over a family of separations.

- [DE-RECEIVER](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/README.md) · Extension · **Can a receiver using only the material field resolve the shift?**
  **Answered in scope.** [`LeanDarkEnergy.Station.CircularSector.Pulse.Pickup.ordered`](https://github.com/gpartin/LeanDarkEnergyDerivation/blob/5784648612342c54cf701dff215f066fd07ae6b1/LeanDarkEnergy/PulsePickup.lean#L205) A calibrated downstream material reading recovers the two ordered phase shifts of the prepared finite V1 pulses. Requires the incident calibration and an initially blank downstream site. The populated receiver uses a different preparation and delay.

## LeanDarkMatterDerivation

[Reviewed revision 6e72565d5](https://github.com/gpartin/LeanDarkMatterDerivation/tree/6e72565d5a38cbeaca9dd5982748ff7f70b381cc)

- [DM-ANGLE](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/SURPLUS.md) · Tracked · **Does a residual chi dent yield an outgoing deflection beyond a matched source control?**
  Transfer from three first-contact trials to escaping radiation. Keep the same preparation and distinguish the optical and energy measurements.

- [DM-BULK](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Tracked · **Does the main escaping pulse keep an inward excess after separation?**
  Track the captured fraction, exchange and remaining matter on both histories.

- [DM-DETECT](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Tracked · **Can separated material detectors measure a calibrated surplus angle?**
  Compare outgoing directions and the matter calibration under fixed-scale refinement.

- [DM-HALO](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/PERSISTENCE.md) · Tracked · **Can a lasting halo be inferred beyond the demonstrated transient?**
  Establish a sustained regional profile and its operational signature.

- [DM-LAYER3](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V2_STAGES.md) · Tracked · **Does the original one-site clock estimate exceed the actual energy at layer three?**
  Use that exact history. The collective comparison and later layer-37 witness use different data.

- [DM-PERSIST](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/README.md) · Tracked · **Can a maintained matter distribution sustain a positive regional surplus and inward acceleration?**
  A finite compact launch has a no-floor obstruction. Need a common evolving history with sustained loading.

- [DM-CLOCK](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/CLOCK_INFERENCE.md) · Extension · **How robust is the inferred excess to kinetic changes and timing error?**
  Bound the estimator uncertainty on a changing background.

- [DM-CONTROL](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/RELOADING.md) · Extension · **Can a dynamical ordinary-matter control isolate the excess during replenishment?**
  Track transfer and residual energy on matched preparations.

- [DM-REGION](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/STAGE2_SIGNAL.md) · Extension · **How does the finite dent measurement scale at fixed physical resolution?**
  Construct an internal measurement and control its continuum error for the stated spatial profile.

- [DM-RESIDUAL](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/POINT_LAUNCH.md) · Extension · **Which late responses survive after a localized disturbance clears the region?**
  Separate local recovery from energy returning through neighboring bonds.

- [DM-TRAIN](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/V3/SUBSEQUENT.md) · Extension · **Do later pulses on a common history show a consistent excess?**
  Handle overlap and probe backreaction beyond isolated delays.

- [DM-WIDTH](https://github.com/gpartin/LeanDarkMatterDerivation/blob/6e72565d5a38cbeaca9dd5982748ff7f70b381cc/RECOVERY_SCALE.md) · Extension · **How does recovery vary across intermediate depression widths?**
  Determine the range of any scaling law under matched preparations.

## LeanDiracDerivation

[Reviewed revision 3dea633b9](https://github.com/gpartin/LeanDiracDerivation/tree/3dea633b9ffa47e35a7635211b951ea493977ada)

- [DIRAC-LOCAL](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/README.md) · Tracked · **Can the free electron sector be realized by nonlinear localized transport?**
  Identify a common action and prove localization and source-free transport beyond linearization.

- [DIRAC-COPY](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **Can native dynamics distinguish the two rank-four sectors?**
  Derive a selection or demonstrate operational equivalence without dropping a copy.

- [DIRAC-COUPLING](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **What interaction would make the free modes electrically charged?**
  Connect the free sector to an independently measured and normalized source.

- [DIRAC-DATA](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **Which general initial data converge to free Dirac evolution on a fixed time interval?**
  **Partial.** [`LeanDirac.positive_packet_convergence`](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/LeanDirac/SpectralTails.lean#L213) Continuous-time positive spectral readouts with summable amplitude caps converge in the long-wave regime on bounded time intervals. General centered-time and fixed nonzero physical momentum data remain open.

- [DIRAC-EXCHANGE](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **Do two excitations exhibit fermionic exchange and exclusion?**
  One-particle spin data leave the many-particle rule undetermined.

- [DIRAC-FRAME](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/PROOF_CHAIN.md) · Extension · **Does a varying native orientation produce a physical frame connection?**
  Derive the orientation choice and distinguish changes of basis from interactions.

- [DIRAC-MAGNETIC](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **What magnetic moment and anomaly would a probe measure?**
  Derive the response to applied fields and separate leading and higher-order terms.

- [DIRAC-STABILITY](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **If localized data exist, do they remain stable in free motion?**
  Control deformation and energy loss for the coupled fields.

- [DIRAC-UNITS](https://github.com/gpartin/LeanDiracDerivation/blob/3dea633b9ffa47e35a7635211b951ea493977ada/docs/CLAIMS.md) · Extension · **Can the absolute mass scale be predicted independently?**
  Identify an independent scale and an experimental test without using the electron mass as its own prediction.

## LeanGaugeDerivation

[Reviewed revision f6de20bd2](https://github.com/gpartin/LeanGaugeDerivation/tree/f6de20bd2b62e6c4960f279b0f2e3745242ec32e)

- [GAUGE-CHARGE](https://github.com/gpartin/LeanGaugeDerivation/blob/f6de20bd2b62e6c4960f279b0f2e3745242ec32e/README.md) · Tracked · **Can the phase current be identified with physical electric charge?**
  Derive the operational coupling and a material detector response.

- [GAUGE-BOUNDARY](https://github.com/gpartin/LeanGaugeDerivation/blob/f6de20bd2b62e6c4960f279b0f2e3745242ec32e/NOETHER.md) · Extension · **Can a region support nonzero net charge with compensating boundary flux?**
  Account for the zero total divergence on a periodic domain.

- [GAUGE-CURRENT](https://github.com/gpartin/LeanGaugeDerivation/blob/f6de20bd2b62e6c4960f279b0f2e3745242ec32e/NOETHER.md) · Extension · **When can the measured source agree with the phase current?**
  Respect the conjugation counterexample. Identify admissible data or an independently justified readout.

- [GAUGE-LINK](https://github.com/gpartin/LeanGaugeDerivation/blob/f6de20bd2b62e6c4960f279b0f2e3745242ec32e/DYNAMICS.md) · Extension · **Can link interactions be recovered from the two native fields?**
  Distinguish an independent link model from a derived observable of the original action.

- [GAUGE-SOURCE](https://github.com/gpartin/LeanGaugeDerivation/blob/f6de20bd2b62e6c4960f279b0f2e3745242ec32e/FACE_FIELDS.md) · Extension · **Which contributions to the face source are due to moving matter?**
  Separate the signal that survives with zero matter before claiming a sourced field law.

## LeanGravityDerivation

[Reviewed revision dc0c63d35](https://github.com/gpartin/LeanGravityDerivation/tree/dc0c63d353f2d241147eff7d3fd59e23cf5a8c4d)

- [GR-MOTION](https://github.com/gpartin/LeanGravityDerivation/blob/dc0c63d353f2d241147eff7d3fd59e23cf5a8c4d/README.md) · Tracked · **Does the inverse-distance clock response imply orbital acceleration of a freely moving probe?**
  Connect the static estimator to a dynamical trajectory in calibrated internal units.

- [GR-FIELD](https://github.com/gpartin/LeanGravityDerivation/blob/dc0c63d353f2d241147eff7d3fd59e23cf5a8c4d/README.md) · Extension · **Which dynamical field equation describes the inferred geometry beyond the static limit?**
  Derive the time-dependent source law and its domain before a relativistic identification.

- [GR-MASS](https://github.com/gpartin/LeanGravityDerivation/blob/dc0c63d353f2d241147eff7d3fd59e23cf5a8c4d/README.md) · Extension · **Does the source mass inferred with clocks agree with independently measured inertia?**
  Use a common calibration for the source, probe and inverse-distance limit.

- [GR-TWO](https://github.com/gpartin/LeanGravityDerivation/blob/dc0c63d353f2d241147eff7d3fd59e23cf5a8c4d/README.md) · Extension · **Can two live bodies generate and respond to each other's field?**
  Derive mutual acceleration including backreaction rather than a prescribed source.

## LeanHiggsSelfCouplingDerivation

[Reviewed revision 451d833f6](https://github.com/gpartin/LeanHiggsSelfCouplingDerivation/tree/451d833f671b8da36f9ec0a478998ca0e468c33c)

Placeholder. No published proof or research plan to index.

## LeanKleinGordonDerivation

[Reviewed revision 8f95cd2f9](https://github.com/gpartin/LeanKleinGordonDerivation/tree/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f)

- [KG-DATA](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/README.md) · Tracked · **Can transverse long-wave convergence be extended to arbitrary initial data?**
  **Partial.** [`KleinGordonFormal.no_uniform_spike_limit`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/KleinGordonFormal/Core/KleinGordon016Data.lean#L67) A bounded single-site datum defeats uniform reconstruction even at initial time. Vanishing initial tails transfer by stability. Integral norms require separate arguments.

- [KG-BRANCH](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **Which other background branches carry propagating modes?**
  **Partial.** [`KleinGordonFormal.Spring.vacuum_step`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/KleinGordonFormal/Core/KleinGordon017Spring.lean#L222) The transverse chi spring supports centered waves at radius 19. The zero state's squared frequency is negative throughout this branch. This tangent result does not classify arbitrary populated backgrounds.

- [KG-NONLINEAR](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **For how long do nonlinear trajectories shadow the transverse limit?**
  **Partial.** [`KleinGordonFormal.Shadow.finite_shadow`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/KleinGordonFormal/Core/KleinGordon018Shadow.lean#L127) Real orthogonal native histories admit a finite-horizon position and velocity error bound in terms of Psi amplitude and live chi displacement. Propagation of the amplitude bounds from initial data alone remains open.

- [KG-OBSERVE](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **Can material clocks and rulers calibrate this dispersion relation?**
  **Partial.** [`KleinGordonFormal.LocalScale.recover_symbol`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/KleinGordonFormal/Core/KleinGordon019LocalScale.lean#L146) Three material samples at each of two centers on one coupled update recover the C19 spatial symbol after correcting for the measured amplitude. The common step cancels. A prepared flat reference and cosine crest probe local curvature. Sustained time standards, ranging and absolute units remain open.

- [KG-QUANTA](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **Can these classical modes be given an interacting quantum particle interpretation?**
  Supply the quantization and observable rules separately from the wave equation.

- [KG-RECONSTRUCT](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **How does lattice reconstruction converge at fixed physical resolution?**
  **Answered in scope.** [`KleinGordonFormal.reconstruction_converges`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/KleinGordonFormal/Core/KleinGordon015Reconstruction.lean#L54) Lower-corner reconstruction of position and staggered velocity on a fixed horizon for uniformly Lipschitz sampled references. No fixed mass scaling or instantaneous velocity identification.

- [KG-STAR](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/docs/CLAIM_BOUNDARY.md) · Extension · **Does the shared finite action specialize to this incident-star variation?**
  **Answered in scope.** [`KGBridge.periodic_variation`](https://github.com/gpartin/LeanKleinGordonDerivation/blob/8f95cd2f90ab8be4a49c8abb18753efbdd2d090f/Bridge/KGBridge.lean#L178) C19Core global potential yields the local derivative on the periodic lift, including coincident neighbors. The one-site self-loop case is excluded. This is a potential derivative, not a kinetic clock proof.

## LeanKleinGordonLax

[Reviewed revision d216e639e](https://github.com/gpartin/LeanKleinGordonLax/tree/d216e639e4f9dfec6806c2cd64fab5bd2a0722c0)

Submission copy. Follow LeanKleinGordonDerivation for questions.

## LeanKleinGordonPalomar

[Reviewed revision 957ed546c](https://github.com/gpartin/LeanKleinGordonPalomar/tree/957ed546c7d6de1c88dc82eb6ce85d9c3124ee9d)

Submission copy. Follow LeanKleinGordonDerivation for questions.

## LeanLensingDerivation

[Reviewed revision a68cf38ca](https://github.com/gpartin/LeanLensingDerivation/tree/a68cf38ca3828ce098abd86531d625df909d4758)

- [LENS-BOUND](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Tracked · **Can the perturbation bounds be made uniform through late times?**
  Ensure that the measurement aperture retains a nonvanishing fraction.

- [LENS-DETECT](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Tracked · **Can separated internal detectors recover an outgoing direction?**
  Derive readings from the surviving packet and account for losses.

- [LENS-FLUX](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/ACCUMULATION.md) · Tracked · **What fixes the sign of the cumulative turn when all outgoing energy is included?**
  Control the forward denominator and the later contributions.

- [LENS-FORWARD](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Tracked · **Is total forward transmission positive and finite for the actual pulse?**
  Prove the denominator bound independently of a transverse sign test.

- [LENS-INTERFACE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/LENSING.md) · Tracked · **What transmission and reflection follow at a substrate interface?**
  Derive the interface conditions in the chosen branch.

- [LENS-PASSAGE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/PASSAGE.md) · Tracked · **When is the main signal clear of the interaction region?**
  Control support and tails beyond first passage.

- [LENS-REFERENCE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/RED_TEAM.md) · Tracked · **Are the local force and centered displacement costs summable over all times on the two-plane reference?**
  Bound the zero-source history first, then the source differences or their signed cancellation.

- [LENS-REFINE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Tracked · **Does transported packet energy converge to the phase prediction on the occupied history?**
  Control update error, mode conversion and concentration jointly.

- [LENS-RETURN](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/SURVIVING_BOUNDS.md) · Tracked · **How much of the outgoing signal can return through a finite aperture?**
  Control missed energy and return flow before interpreting a far-field angle.

- [LENS-TURN](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/STAGES.md) · Tracked · **What is the final inward turn of the escaping carrier?**
  Prove survival of transported signal and a uniform outgoing bound. A local impulse alone is insufficient.

- [LENS-WAKE](https://github.com/gpartin/LeanLensingDerivation/blob/a68cf38ca3828ce098abd86531d625df909d4758/WAKE.md) · Extension · **How does the wake affect subsequent signals on one history?**
  Separate residual source response from the first signal's backreaction.

## LeanLorentzInvariance

[Reviewed revision 5a55407bc](https://github.com/gpartin/LeanLorentzInvariance/tree/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd)

- [LORENTZ-CLASS](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/docs/Stage7.md) · Extension · **What is the largest class of observables with the stated covariance?**
  Give explicit inclusion criteria consistent with finite-lattice obstructions.

- [LORENTZ-DATA](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/docs/Stage7.md) · Extension · **Do finite-region measurements converge for more general data?**
  **Partial.** [`LeanLorentz.aperture_frame`](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/LeanLorentz/Aperture.lean#L53) Matched observation bins with window mismatch and summable tails. Convergence requires vanishing chart and tail budgets. Independent unmatched events and arbitrary fixed boosts are outside this estimate.

- [LORENTZ-INTERACTION](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/docs/Stage7.md) · Extension · **Do interacting clocks and rulers transform consistently?**
  Prove covariance of their measured ratios including backreaction.

- [LORENTZ-MOVING](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/docs/Stage6.md) · Extension · **Can freely moving sources and receivers implement the timing protocol?**
  Derive emission, detection and tail errors from material fields.

- [LORENTZ-PROBE](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/docs/Stage3.md) · Extension · **Can an inhabitant excite and detect the excluded modes?**
  **Partial.** [`LeanLorentz.Pickup.resolve`](https://github.com/gpartin/LeanLorentzInvariance/blob/5a55407bc4d10ce2a0c003ae04e6a5e04006bdbd/LeanLorentz/MaterialPickup.lean#L104) The next Psi paired with the earlier local chi distinguishes parallel and orthogonal transverse preparations on an explicit periodic probe. A contrast greater than twice the error is necessary and sufficient for nonoverlapping readings. Single-step aligned excitation in the shared update. Resolving free mode propagation or boost failure with a moving apparatus remains open.

## LeanMaxwellDerivation

[Reviewed revision 3ef660b42](https://github.com/gpartin/LeanMaxwellDerivation/tree/3ef660b428be718007af61f89d39d5c2a59b4309)

- [MAX-BALANCE](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **When do the radiation energy and momentum agree with native conservation laws?**
  **Partial.** [`LeanEinstein.Wave.joint_limit`](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/LeanMaxwellDerivation/CenteredMomentum.lean#L97) On an exact single carrier, native site energy and centered momentum are invariant and converge after rescaling to the summed Maxwell quadratures. No general nonlinear energy or momentum current for interacting packets.

- [MAX-CHARGE](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **Can charged matter generate the measured field and respond to it?**
  Compare the Gauge source and current definitions on the same branch.

- [MAX-MEDIUM](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **How does radiation propagate on varying live backgrounds?**
  **Partial.** [`LeanEinstein.Wave.unchanged_carrier`](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/LeanMaxwellDerivation/Medium.lean#L98) Three matching full chi layers of the exact vacuum carrier force bounded middle-layer Psi to vanish. The radial test includes reciprocal bond loading. A changed chi history could support the same optical readout. Propagation on general backgrounds remains open.

- [MAX-PACKETS](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **Which arbitrary packet superpositions obey the four field equations?**
  **Partial.** [`MaxwellPackets.compatible`](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/Packets/MaxwellPackets.lean#L245) Finite transverse sums give both sampled fields and all four continuum equations. Native evolution requires density 361 or zero at every force evaluation. Infinite packets and general matter backgrounds are outside the classification.

- [MAX-SELECT](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **What selects the prepared radiation modes and face readout?**
  **Partial.** [`LeanEinstein.Wave.hands_unselected`](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/LeanMaxwellDerivation/Selection.lean#L16) Two preparations have opposite signed electric readings despite identical site energies, bias and centered momentum. This excludes selection by those quantities alone. Mode preparation and the choice of readout remain open.

- [MAX-UNITS](https://github.com/gpartin/LeanMaxwellDerivation/blob/3ef660b428be718007af61f89d39d5c2a59b4309/RADIATION.md) · Extension · **Can internal standards determine the measured propagation speed and field units?**
  Separate lattice normalization from an independent physical calibration.

## LeanMetricDerivation

[Reviewed revision 7aac84205](https://github.com/gpartin/LeanMetricDerivation/tree/7aac8420597fbd95f4bb634f20727d88bd528c0d)

- [METRIC-DETECT](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/DERIVATION.md) · Extension · **Can a material detector realize the ranging protocol?**
  **Partial.** [`LeanMetric.LocalTensor.clock_on_orbit`](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/LeanMetric/MaterialClock.lean#L35) On the exact uniform orbit, adjacent longitudinal Psi samples at a known step recover the absolute radius divided by 19. The transverse phase test is for one linearized mode. A material round trip on the same nonlinear preparation remains open.

- [METRIC-PACKET](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/DERIVATION.md) · Extension · **Does the metric readout survive finite boundaries and nonlinear packet evolution?**
  **Partial.** [`LeanMetric.LocalTensor.packet_bound`](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/LeanMetric/PacketReadout.lean#L16) The weighted mode spread and sample errors control a coherent packet reading relative to the first sample magnitude. The companion clock estimate identifies the residual scaling required for calibration. Actual nonlinear and boundary errors are not supplied by the estimate. Near cancellation can defeat phase recovery.

- [METRIC-SYNC](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/REVIEW.md) · Extension · **What justifies isotropic ranging and reciprocal one-way travel times?**
  **Partial.** [`LeanMetric.Timing.reciprocal_iff`](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/LeanMetric/Synchronization.lean#L49) A reciprocal timing table with identical closed-trip readings exists exactly when triangles based at one station agree in both directions. Radar is insensitive to one-way clock offsets. Additive times on a complete network. A direction-independent limiting radar ruler still requires a common outer mode and the specified return-time law.

- [METRIC-UNIVERSAL](https://github.com/gpartin/LeanMetricDerivation/blob/7aac8420597fbd95f4bb634f20727d88bd528c0d/README.md) · Extension · **Do different signals and freely moving massive probes infer one metric?**
  Compare branches and derive probe paths rather than assigning geodesics.

## LeanRedShiftDerivation

[Reviewed revision 7a3df8881](https://github.com/gpartin/LeanRedShiftDerivation/tree/7a3df8881670cc77863dac6bbc0edf25d2ff9031)

- [RS-ACTION](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/docs/CLAIMS.md) · Extension · **Does the complete action variation reproduce the executable clock update?**
  **Partial.** [`ClockBridge.flat`](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/Bridge/ClockBridge.lean#L75) Historical uniform radial clock variation. Its positive squared frequency cannot be reused for the flat v40.5 vacuum. The complete material clock update on a populated state is open.

- [RS-CALIBRATION](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/docs/CLAIMS.md) · Extension · **Can independent physical units yield a quantitative gravitational redshift prediction?**
  Fix time and length scales and specify the regime of comparison to relativity.

- [RS-POTENTIAL](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/docs/CLAIMS.md) · Extension · **Does measured source energy generate the needed terrestrial potential difference?**
  Derive both clock environments from the source.

- [RS-SOURCE](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/docs/CLAIMS.md) · Extension · **Can a freely evolving source form and maintain the reference signal?**
  **Partial.** [`Carrier405.stationary_control`](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/Bridge/Reading405.lean#L49) A freely evolving v40.5 material train sustains equal phase increments and unit endpoint ratio at arbitrary sites and times. A distinct plane release has an exact first arrival at every positive axial displacement. The train is prepared everywhere. The finite-width release is infinite transversely. Formation and sustained emission from a compact source remain open.

- [RS-TRAVEL](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/docs/CLAIMS.md) · Extension · **Does a released wave retain the predicted frequency on arrival?**
  **Partial.** [`Carrier405.local_comparison`](https://github.com/gpartin/LeanRedShiftDerivation/blob/7a3df8881670cc77863dac6bbc0edf25d2ff9031/Bridge/Arrival405.lean#L153) On the same free v40.5 plane release the first signal increment per local material increment is above one half at the source and strictly between zero and one half at the adjacent receiver. A first-interval comparison excludes automatic rate preservation. It does not establish sustained packet behavior or gravitational redshift.

## LeanRedShiftPalomar

[Reviewed revision 1fda57dee](https://github.com/gpartin/LeanRedShiftPalomar/tree/1fda57deeec99a6e467da0694e282efa4c5382bb)

Submission copy. Follow LeanRedShiftDerivation for questions.

## leanrhdetivation

[Reviewed revision 03fc0704e](https://github.com/gpartin/leanrhdetivation/tree/03fc0704e7e024985036788ef97f327de2b4f4d6)

Separate arithmetic project. Its questions do not assert a physical result.

- [RH-LAYERS](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Tracked · **Can a nontrivial three-layer relation improve the divisibility estimate?**
  Exclude the unrestricted axis equivalence and include the construction cost.

- [RH-RATE](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/README.md) · Tracked · **Can C19 directional sampling reduce an arithmetic proof obligation?**
  A divisibility rate comparison alone does not establish the target theorem.

- [RH-COST](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Extension · **Does the route simplify the final proof relative to a direct argument?**
  Compare the full dependency and proof cost at the same endpoint.

- [RH-GLOBAL](https://github.com/gpartin/leanrhdetivation/blob/03fc0704e7e024985036788ef97f327de2b4f4d6/docs/PLAN.md) · Extension · **Does a local gain transfer to all heights with compatible reference data?**
  Prove uniformity and check the final implication independently.

## LeanSchrodingerDerivation

[Reviewed revision 27c3d0b03](https://github.com/gpartin/LeanSchrodingerDerivation/tree/27c3d0b032cb0b7c6a372ef8279217545df042cf)

- [SCH-BORN](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/docs/CLAIM_BOUNDARY.md) · Extension · **Can a material detector give a probability interpretation to the wavefunction?**
  Relate the conserved quantity to measurement statistics and the Born rule.

- [SCH-DIRAC](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/docs/CLAIM_BOUNDARY.md) · Extension · **Can the free Dirac result discharge the mass-shell assumption directly?**
  **Answered in scope.** [`SchrodingerPackets.handoff`](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/Packets/SchrodingerPackets.lean#L24) Positive free C19 branch at mass 19 using spectral momentum. General varying mass is outside this result.

- [SCH-ERROR](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/docs/CLAIM_BOUNDARY.md) · Extension · **How large is the correction for a low-momentum band over finite time?**
  **Answered in scope.** [`SchrodingerPackets.bandBound`](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/Packets/SchrodingerPackets.lean#L45) Finite scaled phase sums on bounded time and kinetic bands. The amplitudes and spatial phases are fixed across the comparison.

- [SCH-PACKET](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/docs/CLAIM_BOUNDARY.md) · Extension · **Can a general position-space wavefunction be reconstructed from the mode result?**
  **Partial.** [`SchrodingerPackets.infiniteEquation`](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/Packets/SchrodingerPackets.lean#L157) Pointwise spectral reconstruction for absolutely summable amplitudes. The free equation requires finite derivative moments. General square-integrable initial states remain open.

- [SCH-POTENTIAL](https://github.com/gpartin/LeanSchrodingerDerivation/blob/27c3d0b032cb0b7c6a372ef8279217545df042cf/docs/CLAIM_BOUNDARY.md) · Extension · **Can an effective potential be derived on a varying substrate?**
  Control the additional gradient and coupling terms.

## LeanSchrodingerPalomar

[Reviewed revision bb837a7e7](https://github.com/gpartin/LeanSchrodingerPalomar/tree/bb837a7e7d12660704db514091590741db442c11)

Submission copy. Follow LeanSchrodingerDerivation for questions.
