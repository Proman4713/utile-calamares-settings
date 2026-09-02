#!/usr/bin/env python3

"""
This uses ubuntu-drivers similar to how Subiquity does to automatically install proprietary drivers
"""

import libcalamares
import shutil
import subprocess
import utils

def run():
	if shutil.which('ubuntu-drivers') is None:
		raise RuntimeError('ubuntu-drivers not found')

	list_oem = [
		'ubuntu-drivers',
		'list-oem',
	]
	list_normal = [
		'ubuntu-drivers',
		'list',
		'--recommended'
	]
	
	libcalamares.utils.debug(f'Running ubuntu-drivers to get list of drivers')

	normal_drivers = []
	try:
		driver_result = utils.subprocess_run_in_chroot(list_normal, capture_output=True, text=True, check=True)
		normal_drivers = utils._drivers_from_output(driver_result.stdout)
		libcalamares.utils.debug(f'Available drivers: {normal_drivers}')
	except subprocess.CalledProcessError as e:
		return ('Failed to get list of drivers', str(e.stderr))

	try:
		oem_metapackages = []
		oem_result = utils.subprocess_run_in_chroot(list_oem, capture_output=True, text=True, check=True)
		tmp_metapackages = utils._oem_metapackages_from_output(oem_result.stdout)
		oem_metapackages = [
			utils.OEMMetaPkg(
				name = pkg,
				wants_oem_kernel = utils.wants_oem_kernel(pkg)
			)
			for pkg in tmp_metapackages
		]
	except subprocess.CalledProcessError as e:
		return ('Failed to get list of OEM metapackages', str(e.stderr))

	# TODO: do anything with that kernel information since Subiquity and curtin seem to do so much
	kernel_package = None
	for pkg in oem_metapackages:
		if pkg.wants_oem_kernel:
			kernel_package = utils.flavor_to_pkgname('oem')

			libcalamares.utils.debug('overriding kernel flavor to "oem" according to the OEM metapkg info')

	libcalamares.utils.debug(f"OEM meta-packages to install: {", ".join(oem_metapackages)}")
	utils.install_oem_metapackages(oem_metapackages)

	if len(normal_drivers) > 0:
		install = [
			'ubuntu-drivers',
			'install',
			'--no-oem'
		]
		libcalamares.utils.debug(f'Installing {len(normal_drivers)} new drivers')
		try:
			utils.subprocess_run_in_chroot(install, check=True)
		except subprocess.CalledProcessError as e:
			return ('Failed to install drivers', str(e.stderr))
	else:
		libcalamares.utils.debug('No drivers to install')