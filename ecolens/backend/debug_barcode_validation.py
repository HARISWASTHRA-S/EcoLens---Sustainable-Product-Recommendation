import sys

sys.path.append('.')

from services.barcode_utils import is_valid_barcode
from services.openfoodfacts_service import lookup_openfoodfacts_product

codes = ['5449000000996', '8714789946258', '4009900037851', '1234567890128', '0001234567895']

for code in codes:
    result = lookup_openfoodfacts_product(code)
    print(code, 'valid=', is_valid_barcode(code), 'status=', result.get('status'), 'error=', result.get('error'))
    if result.get('status') == 'success':
        env = result.get('environmental_data', {})
        print('product=', result.get('product_name'))
        print('score=', env.get('eco_score_score'), 'grade=', env.get('eco_score_grade'), 'impact=', env.get('environment_impact_level'))
    print('---')
