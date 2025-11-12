import warnings
from sqlalchemy.exc import SAWarning
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=SAWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)

import json
import rasterio
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import earthpy.plot as ep
from itertools import chain
from math import ceil
from rasterio.plot import show
from pathlib import Path
from contextlib import contextmanager
from matplotlib.colors import ListedColormap


@contextmanager
def plot(nrows, ncols, figsize=None):
    if figsize is None:
        figsize = (ncols * 6, nrows * 3)

    fig, axs = plt.subplots(nrows, ncols, figsize=figsize)
    if nrows == 1 and ncols == 1:
        axs = [axs]
    
    if nrows == 1 or ncols == 1:
        yield fig, iter(axs)
    else:
        yield fig, chain(*(iter(ax) for ax in axs))


def get_attribute_table(tiled_layer_path):
    metadata_path = Path(tiled_layer_path).with_suffix(".json")
    if not metadata_path.exists():
        return None

    attribute_table = json.load(open(metadata_path, "rb")).get("attributes")
    if attribute_table:
        attribute_table = {int(k): v for k, v in attribute_table.items()}
    
    return attribute_table


def plot_shapefile(shapefile, attributes, ncols=2, concatenate=False):
    if len(attributes) == 1 or concatenate:
        ncols = 1
        nrows = 1
    else:
        nrows = int(ceil(len(attributes) / ncols))
    
    with plot(nrows, ncols) as (_, axs_it):
        gdf = gpd.read_file(shapefile)
        if concatenate:
            ax = next(axs_it)
            ax.set_axis_off()
            out_attr = "plot_attributes"
            gdf[out_attr] = gdf[attributes[0]].astype(str)
            for attr in attributes[1:]:
                gdf[out_attr] = gdf[out_attr] + " | " + gdf[attr].astype(str)
                ax.set_title(f"{Path(shapefile).name}: {' | '.join(attributes)}")
                gdf.plot(ax=ax, column=out_attr, legend=True)
        else:
            for attr in attributes:
                ax = next(axs_it)
                ax.set_axis_off()
                ax.set_title(f"{Path(shapefile).name}: {attr}")
                gdf.plot(ax=ax, column=attr, legend=True)

        plt.tight_layout()


def plot_rasters(path, ncols=2):
    layers = sorted(
        list(Path(path).glob("*.tiff")) + list(Path(path).glob("*.tif")),
        key=lambda p: (
            int(p.name.split("timestep=")[1].split("-")[0])
            if "timestep" in p.name else 0
        )
    )

    if len(layers) == 1:
        ncols = 1

    nrows = int(ceil(len(layers) / ncols))
    with plot(nrows, ncols) as (fig, axs_it):
        for layer in layers:
            with rasterio.open(layer) as src:
                ax = next(axs_it)
                ax.set_axis_off()
                cmap = None
                labels = None
                attribute_table = get_attribute_table(layer)
                if attribute_table:
                    labels = [f"{v}" for v in attribute_table.values()]
                    cmap = ListedColormap(
                        plt.colormaps["tab20"](range(len(attribute_table.keys())))
                    )

                show(src, ax=ax, title=layer.name, cmap=cmap)
                if labels:
                    ep.draw_legend(ax.get_images()[0], titles=labels)
                else:
                    fig.colorbar(ax.get_images()[0], ax=ax)

        plt.tight_layout()
