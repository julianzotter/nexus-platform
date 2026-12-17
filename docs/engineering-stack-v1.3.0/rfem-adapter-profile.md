# RFEM 5 / RFEM 6 adapter profile (proposal)

- RFEM 5: isolate licensed Windows COM automation behind a local typed worker. Verify installed version, COM type library, supported calls and unit conversion on the target host. Do not send RFEM 6 gRPC calls to RFEM 5.
- RFEM 6: separate vendor gRPC adapter; check supported version, license and schema before calls.
- Geometry: validate DXF units, layer mapping, coordinates, tolerances, connectivity, IFC placement and GUID identity before model creation.
- Typed gateway: validate action, provenance and explicit unit contract; read-only by default. Write requires authorization and isolated model copy. Do not expose COM directly to network. No arbitrary shell or undocumented solver methods.
- Solver verification: check equilibrium, reactions, deformation, convergence and an independent analytical reference; record input/output hashes and source applicability. Normative verification requires licensed standards, edition, national annex and independent review.
- State: PROPOSED; actual COM, gRPC and MCP transport NOT_TESTED. No production release or structural approval.
