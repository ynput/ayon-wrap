import os
import json

import pyblish.api

from ayon_core.pipeline import (
    register_loader_plugin_path,
    register_creator_plugin_path,
    AYON_CONTAINER_ID,
    AVALON_CONTAINER_ID,
)

from ayon_core.host import (
    HostBase,
    ILoadHost,
)
from ayon_wrap import WRAP_HOST_DIR


PLUGINS_DIR = os.path.join(WRAP_HOST_DIR, "plugins")
PUBLISH_PATH = os.path.join(PLUGINS_DIR, "publish")
LOAD_PATH = os.path.join(PLUGINS_DIR, "load")
CREATE_PATH = os.path.join(PLUGINS_DIR, "create")

# Containers stored before AYON ids were used have the avalon id
CONTAINER_IDS = {AYON_CONTAINER_ID, AVALON_CONTAINER_ID}


class WrapHost(HostBase, ILoadHost):
    name = "wrap"

    def __init__(self, workfile_path):
        self._workfile_path = workfile_path
        super(WrapHost, self).__init__()

    def install(self):
        print("Installing Wrap host...")

        pyblish.api.register_host("wrap")
        pyblish.api.register_plugin_path(PUBLISH_PATH)

        register_loader_plugin_path(LOAD_PATH)
        register_creator_plugin_path(CREATE_PATH)
        self.log.debug(PUBLISH_PATH)

    def get_containers(self):
        """Get list of loaded containers.

        Containers are created by filling prepared placeholders with publish
        path of chosen representation and storing this metadata into the
        workfile.

        Returns:
            (list of dict with schema similar to "ayon:container-3.0" -
             "nodeId" added to point to node in Wrap)
        """
        with open(self._workfile_path, "r") as f:
            content = json.load(f)

            metadata = (content.get("metadata", {})
                               .get("AYON_NODE_METADATA", []))

        containers = []
        for item in metadata:
            if item["id"] in CONTAINER_IDS:
                containers.append(item)

        return containers


def containerise(name,
                 namespace,
                 context,
                 loader=None,
                 data=None):
    """
    Containerisation enables a tracking of version, author and origin
    for loaded products.

    Creates dictionary payloads that gets saved into file metadata. Each
    container contains of who loaded (loader) and members (single or multiple
    in case of background).

    Arguments:
        name (str): Name of resulting assembly
        namespace (str): Namespace under which to host container
        context (dict): Representation context
        loader (str, optional): Name of loader used to produce this container.
        data (dict): additional data to store placeholder, nodeId and node_name

    Returns:
        container (str): Name of container assembly
    """
    data = {
        "schema": "ayon:container-3.0",
        "id": AYON_CONTAINER_ID,
        "name": name,
        "namespace": namespace,
        "loader": str(loader),
        "representation": str(context["representation"]["id"]),
        "original_value": data["original_value"],
        "nodeId": data["nodeId"],
        "objectName": data["node_name"]
    }

    return data


