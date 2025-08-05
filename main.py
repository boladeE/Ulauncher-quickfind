import subprocess

from ulauncher.api.client.EventListener import EventListener
from ulauncher.api.client.Extension import Extension
from ulauncher.api.shared.action.RenderResultListAction import RenderResultListAction
from ulauncher.api.shared.action.RunScriptAction import RunScriptAction
from ulauncher.api.shared.event import KeywordQueryEvent
from ulauncher.api.shared.item.ExtensionResultItem import ExtensionResultItem


def find(search, path="~", extra=""):
    import os

    # Expand the path to handle ~ properly
    expanded_path = os.path.expanduser(path)

    try:
        result = subprocess.run(
            f"cd '{expanded_path}' && fd -a {extra} '{search}'",
            shell=True,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return [i for i in result.stdout.splitlines() if i.strip()]
        else:
            return []
    except Exception:
        return []


def get_item(path, name=None, desc=""):
    return ExtensionResultItem(
        icon="images/icon.png",
        name=f"{name if name else path}",
        description=desc,
        on_enter=RunScriptAction(f'xdg-open "{path}"', []),
    )


class DemoExtension(Extension):
    def __init__(self):
        super().__init__()
        self.subscribe(KeywordQueryEvent, KeywordQueryEventListener())


class KeywordQueryEventListener(EventListener):
    def on_event(self, event, extension):
        data = event.get_argument()
        keyword = event.get_keyword()

        fd_keyword = extension.preferences.get("fd")
        fdir_keyword = extension.preferences.get("fdir")
        search_path = extension.preferences.get("dir")
        cut_off = int(extension.preferences.get("cut"))
        show_dirs = (
            extension.preferences.get("show_dirs").lower().replace("\n", "") == "yes"
        )

        # Initialize found to avoid undefined variable
        found = []

        # Only search if we have a search query
        if data and data.strip():
            if fd_keyword == keyword:
                found = find(data, path=search_path)
            elif fdir_keyword == keyword:
                found = find(data, path=search_path, extra="-t d")

        items = []
        i = 0

        while len(items) < cut_off and i < len(found):
            path = found[i]

            items.append(get_item(path))

            # Only add directory item if we still have space and conditions are met
            new_path = "/".join(path.split("/")[:-1]) + "/"
            if (len(items) < cut_off and not path.endswith("/")) and show_dirs:
                items.append(
                    get_item(
                        new_path,
                        name=f"↑Dir: {new_path}",
                        desc="Directory of the file above",
                    )
                )

            i += 1
        return RenderResultListAction(items)


if __name__ == "__main__":
    DemoExtension().run()
