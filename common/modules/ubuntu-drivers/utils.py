from typing import List
import subprocess
import libcalamares
from libcalamares.utils import target_env_call, check_target_env_call, target_env_process_output, check_target_env_output
import attr

"""
!   This is highly guesstimated, there is no real documentation... I had hoped to move away from Ubuntu Desktop Bootstrap in favour of a more well-documented
!   installer like Calamares due to it being made for general use. However, the plague of the Linux desktop prevails...
"""
def subprocess_run_in_chroot(args: subprocess._CMD, *, capture_output: bool, check: bool):
    returnVal = { 'stdout': '', 'returncode': None }
    def getOutput(text):
        returnVal['stdout'] += ('\n' + text)

    if (not capture_output) and (not check):
        returnVal['returncode'] = target_env_call(args)
        return returnVal
    if check and not capture_output:
        returnVal['returncode'] = check_target_env_call(args)
        return returnVal
    if capture_output and not check:
        returnVal['returncode'] = target_env_process_output(args, getOutput)
        return returnVal
    returnVal['stdout'] = check_target_env_output(args)
    return returnVal

# Copyright 2022 Canonical, Ltd.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

#* https://github.com/canonical/subiquity/blob/main/subiquity/models/oem.py
@attr.s(auto_attribs=True)
class OEMMetaPkg:
    name: str
    wants_oem_kernel: bool

#* https://github.com/canonical/subiquity/blob/main/subiquity/server/ubuntu_drivers.py
def _drivers_from_output(output: str) -> List[str]:
        """Parse the output of ubuntu-drivers list --recommended and return a
        list of drivers."""
        drivers: List[str] = []
        # Drivers are listed one per line, but some drivers are followed by a
        # linux-modules-* package (which we are not interested in showing).
        # e.g.,:
        # $ ubuntu-drivers list --recommended
        # nvidia-driver-470 linux-modules-nvidia-470-generic-hwe-20.04
        for line in [x.strip() for x in output.split("\n")]:
            if not line:
                continue
            package = line.split(" ", maxsplit=1)[0]
            if package.endswith("-meta"):
                if package.startswith("oem-") or package.startswith("hwe-"):
                    # Ignore oem-*-meta and hwe-*-meta packages
                    # We do so because we want to treat those as oem packages
                    # which can get installed automatically on appropriate
                    # hardware, instead of gated behind the drivers checkbox
                    # that this function is concerned with.
                    continue
            drivers.append(package)

        return drivers

#* https://github.com/canonical/subiquity/blob/main/subiquity/server/ubuntu_drivers.py
def _oem_metapackages_from_output(output: str) -> List[str]:
        """Parse the output of ubuntu-drivers list-oem and return a list of
        packages."""
        metapackages: List[str] = []
        # Packages are listed one per line.
        for line in [x.strip() for x in output.split("\n")]:
            if not line:
                continue
            metapackages.append(line)

        return metapackages

#* https://github.com/canonical/subiquity/blob/main/subiquity/server/controllers/oem.py (HEAVILY MODIFIED)
def wants_oem_kernel(pkgname: str) -> bool:
        """For a given package, tell whether it wants the OEM or the default
        kernel flavor. We look for the Ubuntu-Oem-Kernel-Flavour attribute in
        the package meta-data. If the attribute is present and has the value
        "default", then return False. Otherwise, return True."""
        try:
            result = subprocess_run_in_chroot([
                'apt-cache',
                'show',
                pkgname
            ], capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as e:
            libcalamares.utils.warning(f'apt-cache show {pkgname} failed: {e.returncode}: {e}')
            return False #! Not sure whether or not we should assume an OEM kernel if we couldn't check...

        for line in result.stdout.decode("utf-8").splitlines():
            if not line.startswith("Ubuntu-Oem-Kernel-Flavour:"):
                continue

            flavor = line.split(":", maxsplit=1)[1].strip()
            if flavor == "default":
                return False
            elif flavor == "oem":
                return True
            else:
                libcalamares.utils.warning(f"{pkgname} wants unexpected kernel flavor: {flavor}")
                return True

        libcalamares.utils.warning(f"{pkgname} has no Ubuntu-Oem-Kernel-Flavour")
        return True

"""
* Source inspiration is in https://github.com/canonical/subiquity/blob/main/subiquity/server/controllers/install.py; however, I stripped it down
* to what sounds reasonable until something breaks 
"""
def install_oem_metapackages(packages: List[OEMMetaPkg]) -> None:
    for pkg in packages:
        subprocess_run_in_chroot([ 'apt-get', 'install', '-y', pkg.name ], check=True)

#* https://github.com/canonical/subiquity/blob/main/subiquity/server/kernel.py
def flavor_to_pkgname(flavor: str) -> str:
    if flavor == "generic":
        return "linux-generic"
    if flavor == "hwe":
        flavor = "generic-hwe"

    # Should check this package exists really but
    # that's a bit tricky until we get cleverer about
    # the apt config in general.
    return f"linux-{flavor}-26.04"