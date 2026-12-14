from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {'id': 1, 'name': '키보드', 'price': 35000, 'stock': 10},
    {'id': 2, 'name': '마우스', 'price': 20000, 'stock': 15},
    {'id': 3, 'name': '모니터', 'price': 250000, 'stock': 5},
    {'id': 4, 'name': '책상', 'price': 150000, 'stock': 3},
    {'id': 5, 'name': '의자', 'price': 80000, 'stock': 8},
]


# 문제 1. 상품 목록 조회 (Query String)
@app.get('/products')
def select_product_list(size: int | None = None):
    print('size : ', size)

    if size is not None and size <= 0:
        raise HTTPException(status_code=400, detail='size must be > 0')

    result = products[:size]
    return {
        'count': len(result),
        'products': result,
    }


# 문제 2. 상품 상세 조회 (Path Variable)
@app.get('/products/{product_id}')
def select_product_one(product_id: int):
    print('product_id : ', product_id)

    for product in products:
        if product['id'] == product_id:
            return product

    raise HTTPException(status_code=404, detail='상품을 찾을 수 없습니다.')


# 문제 3. 상품 등록 (JSON Body)
class Product(BaseModel):
    name: str
    price: int
    stock: int


@app.post('/products', status_code=201)
def product_insert(x: Product):
    print(x)

    if x.name.strip() == '':
        raise HTTPException(status_code=400, detail='name cannot be empty')
    if x.price <= 0:
        raise HTTPException(status_code=400, detail='price must be > 0')
    if x.stock < 0:
        raise HTTPException(status_code=400, detail='stock must be >= 0')

    for product in products:
        if product['name'] == x.name.strip():
            raise HTTPException(status_code=409, detail='name already exists')

    new_product = {
        'id': len(products) + 1,
        'name': x.name.strip(),
        'price': x.price,
        'stock': x.stock,
    }

    products.append(new_product)
    return new_product


# 문제 4. 상품 주문 (Form Data)
@app.post('/orders')
def order(
        product_id: int = Form(),
        quantity: int = Form(),
        customer: str = Form()
):
    print('product_id : ', product_id)
    print('quantity : ', quantity)
    print('customer : ', customer)

    if quantity < 1:
        raise HTTPException(status_code=400, detail='quantity must be > 0')
    if customer.strip() == '':
        raise HTTPException(status_code=400, detail='customer cannot be empty')

    target = None
    for product in products:
        if product['id'] == product_id:
            target = product

    if target is None:
        raise HTTPException(status_code=404, detail='상품을 찾을 수 없습니다.')
    if quantity > target['stock']:
        raise HTTPException(status_code=400, detail='not enough stock')

    # 모든 검사를 통과한 다음 재고 감소
    total_price = target['price'] * quantity
    target['stock'] -= quantity

    return {
        'message': '주문이 완료되었습니다.',
        'customer': customer,
        'product_id': product_id,
        'product_name': target['name'],
        'quantity': quantity,
        'total_price': total_price,
        'remaining_stock': target['stock'],
    }