from datetime import date

from flask import Blueprint, abort, render_template, request, session
from flask_login import current_user

from app.ai.recommender import recommend
from app.expert_system.engine import (EDUCATION_LABELS as _EDU, EDUCATION_LEVELS, NOT_ELIGIBLE, evaluate_rule)
from app.extensions import limiter
from app.models import SavedScheme
from app.utils.constants import DISTRICTS, GENDERS, OCCUPATIONS, RESIDENCE
from app.utils.helpers import parse_int, parse_tristate

from app.models import Scheme, SchemeCategory
from app.services.assessment_service import evaluate_scheme, profile_dict
from app.services.document_service import readiness
from app.services.scheme_service import search_schemes, visible_schemes_query
from app.expert_system.engine import EDUCATION_LABELS
from app.utils.constants import PUBLIC_STATUSES

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    featured = visible_schemes_query().order_by(Scheme.id).limit(4).all()
    categories = SchemeCategory.query.order_by(SchemeCategory.name).all()
    return render_template("index.html", featured=featured, categories=categories)


@bp.route("/schemes")
def schemes():
    q = request.args.get("q", "")[:100]
    category = request.args.get("category", type=int)
    beneficiary = request.args.get("beneficiary", "")[:30]
    district = request.args.get("district", "")[:60]
    education = request.args.get("education", "")[:30]
    page = request.args.get("page", 1, type=int)
    pagination = search_schemes(q, category, beneficiary, district, education).paginate(page=page, per_page=9, error_out=False)
    categories = SchemeCategory.query.order_by(SchemeCategory.name).all()
    saved_ids = set()
    if current_user.is_authenticated:
        saved_ids = {r.scheme_id for r in SavedScheme.query.filter_by(user_id=current_user.id).all()}
    return render_template("schemes/list.html", pagination=pagination, categories=categories, q=q, saved_ids=saved_ids,
                           category=category, beneficiary=beneficiary, district=district, education=education,
                           edu_labels=EDUCATION_LABELS)


@bp.route("/schemes/<slug>")
def scheme_detail(slug):
    scheme = Scheme.query.filter_by(slug=slug).first_or_404()
    is_admin = current_user.is_authenticated and current_user.is_admin
    if scheme.status not in PUBLIC_STATUSES and not is_admin:
        abort(404)
    outcome = ready = tracker = None
    is_saved = False
    if current_user.is_authenticated:
        from app.models import ApplicationTracker
        is_saved = SavedScheme.query.filter_by(user_id=current_user.id, scheme_id=scheme.id).first() is not None
        tracker = ApplicationTracker.query.filter_by(user_id=current_user.id, scheme_id=scheme.id).first()
        outcome = evaluate_scheme(profile_dict(current_user), scheme)
        ready = readiness(current_user, scheme)
        recent = [i for i in session.get("recent", []) if i != scheme.id]
        session["recent"] = ([scheme.id] + recent)[:5]
    return render_template("schemes/detail.html", scheme=scheme, outcome=outcome, ready=ready,
                           is_saved=is_saved, tracker=tracker)


@bp.route("/health")
def health():
    return {"status": "ok"}


QUICK_BOOLS = ["is_student", "studied_govt_school", "pursuing_regular_course", "has_disability",
               "has_bank_account", "owns_pucca_house", "is_family_head", "owns_farmland"]


@bp.route("/quick-check", methods=["GET", "POST"])
@limiter.limit("30 per minute", methods=["POST"])
def quick_check():
    """Try-before-you-register eligibility check. Nothing is stored."""
    ctx = {"districts": DISTRICTS, "genders": GENDERS, "occupations": OCCUPATIONS, "residence": RESIDENCE,
           "edu_levels": [(k, _EDU[k]) for k in EDUCATION_LEVELS]}
    if request.method == "GET":
        return render_template("quick_check.html", results=None, form=None, **ctx)
    form = request.form
    errors = []
    age, err = parse_int(form.get("age"), 0, 110)
    if err:
        errors.append("Age " + err + ".")
    income, err = parse_int(form.get("annual_income"), 0, 100_000_000)
    if err:
        errors.append("Annual family income " + err + ".")
    if errors:
        return render_template("quick_check.html", results=None, form=form, errors=errors, **ctx), 400
    profile = {"age": age, "annual_income": income,
               "gender": form.get("gender") if form.get("gender") in dict(GENDERS) else None,
               "district": form.get("district") if form.get("district") in DISTRICTS else None,
               "residence_type": form.get("residence_type") if form.get("residence_type") in dict(RESIDENCE) else None,
               "education_level": form.get("education_level") if form.get("education_level") in EDUCATION_LEVELS else None,
               "occupation": form.get("occupation") if form.get("occupation") in dict(OCCUPATIONS) else None}
    for f in QUICK_BOOLS:
        profile[f] = parse_tristate(form.get(f))
    outcomes = []
    for sc in visible_schemes_query().order_by(Scheme.name).all():
        conds = [c.to_dict() for c in sc.rule.conditions] if sc.rule else []
        outcomes.append((sc, evaluate_rule(conds, profile, sc.rule.version if sc.rule else 0)))
    ranked = recommend(profile, outcomes)
    not_eligible = [(sc, o) for sc, o in outcomes if o.result == NOT_ELIGIBLE]
    return render_template("quick_check.html", results=ranked, not_eligible=not_eligible, form=form, errors=[], **ctx)


@bp.route("/compare")
def compare():
    ids = [i for i in request.args.getlist("ids", type=int)][:3]
    schemes = visible_schemes_query().filter(Scheme.id.in_(ids)).all() if ids else []
    outcomes = {}
    if current_user.is_authenticated:
        for sc in schemes:
            outcomes[sc.id] = evaluate_scheme(profile_dict(current_user), sc)
    return render_template("schemes/compare.html", schemes=schemes, outcomes=outcomes)


@bp.route("/deadlines")
def deadlines():
    today = date.today()
    upcoming = (visible_schemes_query().filter(Scheme.valid_until.isnot(None), Scheme.valid_until >= today)
                .order_by(Scheme.valid_until).all())
    no_deadline = visible_schemes_query().filter(Scheme.valid_until.is_(None)).order_by(Scheme.name).all()
    return render_template("schemes/deadlines.html", upcoming=upcoming, no_deadline=no_deadline, today=today)


@bp.route("/help")
def help_page():
    return render_template("help.html")
