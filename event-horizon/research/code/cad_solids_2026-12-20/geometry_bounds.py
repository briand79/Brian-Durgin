from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib


def geometry_dimensions(shape):
    bounds = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, bounds, False, False)
    if bounds.IsVoid():
        raise ValueError("cannot measure an empty shape")
    xmin, ymin, zmin, xmax, ymax, zmax = bounds.Get()
    return (xmax - xmin, ymax - ymin, zmax - zmin)
