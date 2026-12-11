from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def tien_vnd(gia_tri):
    chuoi = format(Decimal(gia_tri), ',.2f').rstrip('0').rstrip('.')
    return chuoi.translate(str.maketrans(',.', '.,'))
