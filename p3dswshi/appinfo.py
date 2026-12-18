"""General info for the app, including versioning."""

### standard library import
from collections import namedtuple



### utility function

def _expand_release_level(rl):

    if not rl:
        return rl

    elif rl.startswith('a'):
        return ' (alpha ' + rl[1:] + ')'

    elif rl.startswith('b'):
        return ' (beta ' + rl[1:] + ')'

    elif rl.startswith('rc'):
        return ' (release candidate ' + rl[2:] + ')'

    elif rl.startswith('c'):
        return ' (release candidate ' + rl[1:] + ')'


### versioning

# release level meaning:
#
# '' (empty string) -> stable release
# 'a1', 'a2', etc. -> alpha release
# 'b1', 'b2', etc. -> beta release
# 'rc1', 'rc2', etc. -> release candidate

AppVersion = namedtuple("AppVersion", "major minor micro release_level")

APP_VERSION = AppVersion(1, 0, 0, 'b1')

APP_VERSION_STRING = '.'.join(map(str, APP_VERSION[:3])) + APP_VERSION[3]

APP_VERSION_EXPANDED_STRING = (
    '.'.join(map(str, APP_VERSION[:3]))
    + APP_VERSION[3]
    + _expand_release_level(APP_VERSION[3])
)
