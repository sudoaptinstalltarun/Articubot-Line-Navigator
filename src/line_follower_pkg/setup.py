from setuptools import setup

package_name = 'line_follower_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools', 'opencv-python', 'numpy'],
    zip_safe=True,
    maintainer='tarun',
    maintainer_email='you@example.com',
    description='Line following package for articubot',
    license='Apache License 2.0',
    tests_require=['pytest'],
entry_points={
    'console_scripts': [
        'goal_follower = line_follower_pkg.goal_redline_follower:main', # Your older one
        'guided_follower = line_follower_pkg.guided_line_follower:main', # Add this line!
    ],
},
)