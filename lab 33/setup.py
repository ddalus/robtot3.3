from setuptools import setup

setup(name='group13_robot', version='0.1.0', packages=['group13_robot'],
      data_files=[('share/ament_index/resource_index/packages', ['resource/group13_robot']),
                  ('share/group13_robot', ['package.xml'])],
      install_requires=['setuptools', 'pyserial'],
      entry_points={'console_scripts': [
          'motor_bridge = group13_robot.bridge:main',
          'keyboard = group13_robot.demo:keyboard',
          'spin_demo = group13_robot.demo:spin_demo']})
