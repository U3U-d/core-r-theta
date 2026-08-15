# Mathematical Derivations

## 1. Volumetric Graph

Let the tetrahedral cells be `T_i` with centroids `c_i`.

We form an undirected weighted graph:

- Nodes: tetrahedra `T_i`
- Edges: pairs of tetrahedra that share a face
- Weight:

```text
w_ij = ||c_i - c_j||_2
```

Bottom cells are those with outward boundary faces close to `z_min` and with downward-facing normals.

## 2. Printability Distance Field

For every cell, solve the shortest path distance to the bed-connected source set `B`:

```text
phi_i = min_{p in paths(i -> B)} sum_{(u,v) in p} w_uv
```

This gives a geodesic printability distance rather than a purely vertical distance. Unsupported regions become farther from the bed because they must “route” back through solid material.

## 3. Deformation Objective

We seek deformed vertex positions `v'_k = (x'_k, y'_k, z'_k)` such that `phi` iso-surfaces map onto near-planar layers.

The target height is:

```text
z*_k = z_min + s * phi_k
```

where `s` is a scale factor chosen to preserve the overall height range.

To reduce local shear and keep the field smooth, each coordinate is solved with a graph-Laplacian regularizer:

```text
argmin_q  w_a ||q - q*||^2 + w_i ||q - q0||^2 + lambda q^T L q
```

where:

- `q0`: original coordinate vector
- `q*`: target coordinate vector
- `L`: vertex graph Laplacian
- `w_a`: anchor weight
- `w_i`: identity regularization
- `lambda`: smoothing weight

The `x/y` targets also include a lateral warp term derived from the gradient of `phi`:

```text
[x*, y*] = [x0, y0] - beta * normalize(grad_xy phi)
```

This bends the model slightly along the scalar-field flow to reduce sharp local deformation.

## 4. Foldover Prevention

For each tetrahedron with original signed volume `V_i` and deformed signed volume `V'_i`, require:

```text
V'_i / |V_i| > epsilon
```

with `epsilon > 0`.

If the solved displacement violates this, the displacement is blended back toward identity:

```text
v'_k = v_k + alpha (v'_k - v_k), alpha in (0, 1]
```

until every tetrahedron remains positively oriented and above the minimum volume ratio threshold.

## 5. Piecewise-Affine Forward / Inverse Map

For a tetrahedron with vertices `p0, p1, p2, p3`, a point `x` inside the tetrahedron is represented in barycentric coordinates:

```text
x = lambda0 p0 + lambda1 p1 + lambda2 p2 + lambda3 p3
sum lambda_i = 1
```

The same barycentric weights interpolate the corresponding point in the deformed tetrahedron:

```text
F(x) = lambda0 p0' + lambda1 p1' + lambda2 p2' + lambda3 p3'
```

The inverse map `F^-1` is computed identically in the deformed tessellation.

## 6. Hybrid Rotary Conversion

After inverse deformation, each toolpoint is expressed in the original world frame `(x, y, z)`.

Bed rotation:

```text
A = unwrap(atan2(y, x))
```

Tool tilt uses the surface normal projected into the radial plane. Let:

- `r_hat = normalize([x, y, 0])`
- `z_hat = [0, 0, 1]`
- `n`: local surface normal

After removing the tangential component, the tilt is:

```text
B = atan2(-n · r_hat, n · z_hat)
```

This is the single-DOF tilt that best aligns the nozzle body axis with the local surface normal inside the allowed radial plane.

## 7. Differential Belt Kinematics

The logical axes map to carriage motors with the coupling:

```text
M1 = X + Y + k B
M2 = X - Y - k B
```

where `k` is the belt-to-tool-tilt coupling in millimeters per radian.

The inverse transform is:

```text
X = (M1 + M2) / 2
Y = (M1 - M2) / 2 - k B
```

The remaining axes are:

```text
Z_steps = (Z / lead) * steps_per_rev * gear_ratio
A_steps = A * steps_per_rad
B_steps = B * steps_per_rad
```

## 8. Motion Planning

A weighted 5D segment metric is used to reason about combined translation and rotation:

```text
d = [dx, dy, dz, w_r dA, w_r dB]
```

Segment time must satisfy both linear and rotary limits:

```text
t >= max( ||d_xyz|| / v_xyz_max, |dA| / v_A_max, |dB| / v_B_max )
```

A forward/backward pass then enforces acceleration bounds:

```text
v_i^2 <= v_{i-1}^2 + 2 a_max s_i
```

and a junction heuristic reduces speed further when the weighted turn angle is large.
