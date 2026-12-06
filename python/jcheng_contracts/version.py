"""Contract version constants.

These are three distinct identities and are not required to share a number:

* ``PACKAGE_VERSION`` follows the released interface package / ``VERSION`` file
  and the git tag (RSH-07: it lagged at 0.7.0 while ``VERSION`` was 0.8.0).
* ``CONTRACT_VERSION`` is the protocol contract version, unchanged at 0.1.0.
* ``SCHEMA_VERSION`` is the JSON schema generation.

The runtime handshake uses the exact ``contract_hash`` in
``interface_manifest.json``; these numbers are for humans and compatibility
ranges.
"""

PACKAGE_NAME = "jcheng_interfaces"
PACKAGE_VERSION = "0.8.0"
CONTRACT_VERSION = (0, 1, 0)
SCHEMA_VERSION = 1
