#!/usr/bin/env python3
"""Filter plugin for ansible role zstyblik.linux_image_broom.

MIT License

Copyright (c) 2025 Zdenek Styblik

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
import re
from typing import List

from ansible.errors import AnsibleFilterError


def generate_dpkg_patterns(pkg_names: List[str]) -> List[str]:
    """Generate dpkg patterns."""
    return [
        "{:s}-*".format(pkg_name)
        for pkg_name in pkg_names
    ]


def parse_dpkg_out(
    stdout: List[str],
    pkg_names: List[str],
    current_ver: str,
    arch="amd64"
) -> List[str]:
    """Parse and filter output of dpkg and return installed packages.

    Filter out current kernel version and "meta package".
    """
    if not stdout:
        return []

    re_pkgs = [
        re.compile(r"^{:s}".format(pkg_name))
        for pkg_name in pkg_names
    ]
    # Meta package eg. linux-image-amd64
    meta_pkgs = [
        "{:s}-{:s}".format(pkg_name, arch)
        for pkg_name in pkg_names
    ]
    retval = set([])
    for line in stdout:
        splitted = line.split(" ")
        if not splitted:
            continue

        # splitted should be:
        # * [0]: pkg state
        # * [1]: pkg name
        # we don't care about the rest that much
        splitted = list(filter(lambda x: x != "", splitted))
        if len(splitted) < 2:
            continue
        # Installed packages only
        if splitted[0] not in ["ii", "rc"]:
            continue

        match = False
        for re_pkg in re_pkgs:
            if re_pkg.search(splitted[1]):
                break

        if match:
            continue

        if splitted[1] in meta_pkgs:
            continue
        # eg. "6.1.0-33-amd64" in "linux-image-6.1.0-33-amd64"
        # don't uninstall kernel which is currently running
        if current_ver in splitted[1]:
            continue

        retval.add(splitted[1])

    # set() isn't JSON serializable
    return list(retval)


def to_uninstall(pkgs: List[str], limit: int) -> List[str]:
    """Return list of packages which should be uninstalled.

    Sort the list and return part of it based on limit.
    """
    if limit < 0:
        raise AnsibleFilterError(
            "limit cannot be less than 0, but {} given".format(limit)
        )

    return sorted(pkgs, reverse=True)[limit:]


class FilterModule:
    """Filters used by linux_image_broom role."""

    def filters(self):
        """Return available filters."""
        return {
            "generate_dpkg_patterns": generate_dpkg_patterns,
            "parse_dpkg_out": parse_dpkg_out,
            "to_uninstall": to_uninstall,
        }
