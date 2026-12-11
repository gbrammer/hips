# Licensed under a 3-clause BSD style license - see LICENSE.rst
"""
A Python astronomy package for HiPS : Hierarchical Progressive Surveys.

At the moment a client for HiPS images, but other contributions
(HiPS catalogs or HiPS image generation) welcome!

* Code : https://github.com/hipspy/hips
* Docs : https://hips.readthedocs.io
* License : BSD-3 (see licenses folder for license file)
"""

# Affiliated packages may add whatever they like to this file, but
# should keep this content at the top.
# ----------------------------------------------------------------------------
# from ._astropy_init import *
# ----------------------------------------------------------------------------

#if not _ASTROPY_SETUP_:
    # For egg_info test builds to pass, put package imports here.
from .draw import *
from .tiles import *
from .utils.wcs import WCSGeometry

def cutout_wrapper(xy, frame="icrs", unit="deg", width=128, height=-1, scale=1, invert=False, fov="3 arcsec", projection="TAN", hips_survey="CDS/P/DSS2/red", precise=True, format="png", progress_bar=False, **kwargs):
    """
    Get a HiPS cutout at an requested position

    Parameters
    ----------
    xy : (float, float) or `astropy.coordinates.SkyCoord`
        Target center

    frame, unit : str, str
        coordinate frame and units if scalar coordinates provided

    width, height : int
        Output pixel dimensions.  If ``height < 0``, set ``height = width``.

    fov : str
        Output FoV

    projection : str
        Output projection

    hips_survey : str
        HiPS source, URL or a HiPS source registered with aladin

    precise : bool
        Precise projection

    format : "fits", "png", "jpg"
        Output format

    progress_bar : bool
        Show progress

    Returns
    -------
    result : `hips.draw.ui.HipsDrawResult`
        Output result, e.g., data in ``result.image``

    """
    import os
    import numpy as np
    from astropy.coordinates import SkyCoord
    # from hips import WCSGeometry
    # from hips import make_sky_image

    if isinstance(xy, SkyCoord):
        coord = xy
    else:
        coord = SkyCoord(*xy, unit=unit, frame=frame)

    if height < 0:
        height = width

    geometry = WCSGeometry.create(
         skydir=coord,
         width=width,
         height=height,
         fov=fov,
         coordsys=frame,
         projection=projection,
    )

    if hips_survey.startswith("http"):
        if hips_survey.endswith("properties"):
            properties_url = hips_survey
        else:
            properties_url = os.path.join(hips_survey, "properties")

        survey_ = HipsSurveyProperties.fetch(properties_url)

    else:
        survey_ = hips_survey

    result = make_sky_image(
        geometry,
        survey_,
        format,
        progress_bar=progress_bar
    )

    if scale != 1:
        result.original_image = result.image * 1
        if result.image.dtype == np.uint8:
            minmax = (0, 255)
        else:
            minmax = (0, 1.)

        result.image = np.clip(
            result.image * scale, *minmax
        ).astype(result.image.dtype)

    if invert:
        if result.image.dtype == np.uint8:
            max_value = 255
        else:
            max_value = 1.

        result.image = max_value - result.image
        if result.image.ndim == 3:
            if result.image.shape[2] == 4:
                result.image[:, :, -1] = max_value

    return result
