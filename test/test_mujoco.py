import mujoco
xml = """
<robot name="test">
  <mujoco>
    <compiler boundmass="0.01" boundinertia="0.01"/>
  </mujoco>
  <link name="base_link">
    <inertial>
      <mass value="0.0"/>
      <inertia ixx="0.0" ixy="0.0" ixz="0.0" iyy="0.0" iyz="0.0" izz="0.0"/>
    </inertial>
  </link>
  <link name="leg">
    <inertial>
      <mass value="0.0"/>
      <inertia ixx="0.0" ixy="0.0" ixz="0.0" iyy="0.0" iyz="0.0" izz="0.0"/>
    </inertial>
  </link>
  <joint name="j" type="fixed">
    <parent link="base_link"/>
    <child link="leg"/>
  </joint>
</robot>
"""
try:
    mujoco.MjModel.from_xml_string(xml)
    print("Success")
except Exception as e:
    print(e)
