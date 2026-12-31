# Third-party notices

## Universal Robots ROS 2 description

Some UR10e and UR20 parameters come from the [config directory](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/tree/rolling/config) of `UniversalRobots/Universal_Robots_ROS2_Description`. The upstream repository uses BSD-3-Clause. The upstream license file does not name a copyright holder.

The following table identifies the values used here. Joint numbers start at one.

| Upstream configuration | Values used | Location in this project |
|---|---|---|
| UR10e physical parameters | Shoulder and elbow offsets of 176.2 and 39.3 mm | [armModel.m](src/+rap/armModel.m), UR10e arguments to `build` |
| UR20 physical parameters | Shoulder and elbow offsets of 260 and 43 mm | [armModel.m](src/+rap/armModel.m), UR20 arguments to `build` |
| Joint limits for both models | Planning range of -180 to 180 degrees for joint 3 and -360 to 360 degrees for joints 1, 2, 4, 5 and 6 | [armModel.m](src/+rap/armModel.m), `limitsDeg`. [armTree.m](tools/armTree.m) converts these to radians. |
| [UR20 default kinematics](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/blob/rolling/config/ur20/default_kinematics.yaml) | Six joint origins listed below | [check_arm_model.m](tools/check_arm_model.m), `rosChain` matrices `xyz` and `rpy` |

| UR20 joint | Translation x, y, z (m) | Roll, pitch, yaw (rad) |
|---|---|---|
| 1 | 0, 0, 0.2363 | 0, 0, 0 |
| 2 | 0, 0, 0 | 1.570796327, 0, 0 |
| 3 | -0.862, 0, 0 | 0, 0, 0 |
| 4 | -0.7287, 0, 0.201 | 0, 0, 0 |
| 5 | 0, -0.1593, -3.2672976162492252e-11 | 1.570796327, 0, 0 |
| 6 | 0, 0.1543, -3.1647459019915597e-11 | 1.5707963265897931, pi, pi |

The [model notes](docs/arm_model.md) give the nominal manufacturer DH tables and document the base diameters of 190 mm for UR10e and 245 mm for UR20 that informed the model. The capsule radii in `armModel.m` are project approximations. The [Python reference](tools/reference_arm.py) reads the offsets from that file. No upstream meshes, model files or BED-BPP source data are included. See [sources and reuse](docs/third_party.md) for other references.

## Upstream BSD-3-Clause text

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

   * Redistributions of source code must retain the above copyright
     notice, this list of conditions and the following disclaimer.

   * Redistributions in binary form must reproduce the above copyright
     notice, this list of conditions and the following disclaimer in the
     documentation and/or other materials provided with the distribution.

   * Neither the name of the copyright holder nor the names of its
     contributors may be used to endorse or promote products derived from
     this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.
