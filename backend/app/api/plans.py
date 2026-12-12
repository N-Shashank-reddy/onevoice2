from fastapi import APIRouter

from ..agent import copy_services as cs
from ..agent.copy import idx
from ..agent.numbers import speechify
from ..config import get_settings
from ..models.schemas import ValidateSelectionRequest
from ..services import bus_booking, catalog, mobile_recharge, movie_booking
from ..services import dth_recharge as dth

router = APIRouter(prefix="/api", tags=["catalogue"])


@router.get("/services")
def services(language: str = "te-en"):
    """The four service cards, named in the chosen language, plus the progress-step labels."""
    i = idx(language)
    greet = cs.t("common", "greet_lang", language)
    return {"services": catalog.cards(i), "steps": catalog.steps(i),
            "greeting": {"reply": greet, "speech": speechify(greet, language)},
            "notice": "Sample/demo data for every service. Nothing here is a real recharge or booking."}


@router.get("/dth/plans")
def plans(region: str = None):
    return {"provider": dth.SUPPORTED_PROVIDER, "plans": dth.public_plans(dth.list_plans(region=region)),
            "notice": "Sample/demo data - not live Sun Direct offers."}


@router.post("/dth/validate-selection")
def validate(req: ValidateSelectionRequest):
    ok, errors, plan, sub = dth.validate_selection(req.provider, req.plan_id, req.subscriber_ref)
    return {"valid": ok, "errors": errors, "plan": plan, "subscriber": sub}


@router.get("/mobile/plans")
def mobile_plans(operator: str = None, circle: str = "ap-ts", language: str = "te-en"):
    res = mobile_recharge.fetch({"operator": operator, "circle": circle}, get_settings())
    return {"operators": mobile_recharge.operators(), "circles": mobile_recharge.circles(),
            "options": mobile_recharge.cards(res.items, language), "data_source": res.public()}


@router.get("/movie/shows")
def movie_shows(city: str = None, movie: str = None, language: str = "te-en"):
    res = movie_booking.fetch({"city": city, "movie": movie}, get_settings())
    return {"cities": movie_booking.cities(), "movies": movie_booking.movies(city),
            "options": movie_booking.cards(res.items, language), "data_source": res.public()}


@router.get("/bus/search")
def bus_search(origin: str = None, destination: str = None, language: str = "te-en"):
    res = bus_booking.fetch({"from": origin, "to": destination}, get_settings())
    return {"places": bus_booking.places(), "routes": bus_booking.routes(),
            "options": bus_booking.cards(res.items, language), "data_source": res.public()}
