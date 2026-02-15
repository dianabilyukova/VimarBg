from decimal import Decimal, ROUND_HALF_UP
from django import template
from django.conf import settings

register = template.Library()

def _money(d: Decimal) -> str:
    # 2 знака след запетая, стандартно закръгляне
    return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

@register.filter
def bgn_to_eur(value):
    if value in (None, ""):
        return ""
    bgn = Decimal(str(value))
    eur = bgn / settings.BGN_PER_EUR
    return _money(eur)

@register.filter
def eur_to_bgn(value):
    if value in (None, ""):
        return ""
    eur = Decimal(str(value))
    bgn = eur * settings.BGN_PER_EUR
    return _money(bgn)
