# Phân tích lỗi: số dư tiết kiệm online

## 1. Chạy tay balance_after(10000000, 6, 3)

Mã hiện tại gọi đệ quy đến `years == 1`, sau đó mỗi tầng cộng thêm tiền lãi tính từ `principal` ban đầu.

| Tầng (years) | Giá trị trả về | Lãi được tính trên |
|---|---:|---:|
| 1 | 10.600.000 | 10.000.000 |
| 2 | 11.200.000 | 10.000.000 |
| 3 | 11.800.000 | 10.000.000 |

Năm 1 vẫn đúng vì số dư đầu năm thứ nhất chính là `principal` ban đầu. Công thức `principal + principal * rate // 100` tính đúng lãi năm đầu. Nhưng các năm tiếp theo vẫn cộng lãi dựa trên số tiền gửi ban đầu, không dựa trên số dư đã cộng lãi của năm trước, nên không phải lãi kép.

## 2. Phần ghép đúng

Phần ghép phải lấy số dư của năm trước, tính lãi trên số dư đó rồi cộng lại:

```python
previous_balance = balance_after(principal, rate, years - 1)
interest = previous_balance * rate // 100
return previous_balance + interest
```

Với 10.000.000 đồng, lãi 6%:

- Năm 1: 10.000.000 + 600.000 = 10.600.000
- Năm 2: 10.600.000 + 636.000 = 11.236.000
- Năm 3: 11.236.000 + 674.160 = 11.910.160

## 3. years = 0 và cơ sở đúng

Khi `years = 0`, mã hiện tại kiểm tra `years == 1` không đúng, nên gọi:

```python
balance_after(principal, rate, -1)
```

Sau đó tiếp tục gọi -2, -3... và không tiến về trường hợp cơ sở, cuối cùng gây `RecursionError`.

Cơ sở đúng là:

```python
if years == 0:
    return principal
```

Đây là đầu vào hợp lệ nhỏ nhất: gửi tiền và rút ngay, chưa có năm nào được hưởng lãi.

## 4. Chạy tay history(10000000, 6, 2)

- `history(..., years=0)` trả về `[10000000]`.
- `history(..., years=1)` gọi `.append(balance_after(..., 1))`. `append` sửa list tại chỗ nhưng trả về `None`; vì hàm viết `return ...append(...)`, tầng `years=1` trả về `None`.
- Tầng `years=2` nhận `None` từ `history(..., years=1)` rồi thực hiện `None.append(...)`, gây `AttributeError: 'NoneType' object has no attribute 'append'`.

Vì vậy, tầng `years=1` trả về `None`; thao tác ở tầng `years=2` gây `AttributeError`.

## 5. history sau khi sửa; số lời gọi

Có thể lấy lịch sử của năm trước, lấy số dư cuối cùng từ phần tử cuối list, tự tính lãi năm kế tiếp, thêm số dư mới vào list rồi trả về list:

```python
def history(principal, rate, years):
    if years == 0:
        return [principal]

    balances = history(principal, rate, years - 1)
    previous_balance = balances[-1]
    interest = previous_balance * rate // 100
    balances.append(previous_balance + interest)
    return balances
```

Cách này không gọi `balance_after` ở mỗi tầng. Với `years = n`, có n bước đệ quy và n phép tính số dư mới (tổng cộng n+1 lần vào hàm `history`, tính cả tầng cơ sở). Nếu gọi `balance_after(..., years)` ở mỗi tầng, tổng số lần gọi `balance_after` bên trong sẽ là 1 + 2 + ... + n = n(n+1)/2, vì mỗi lần gọi lại tiếp tục đệ quy. Dùng số dư cuối của lịch sử năm trước giúp tránh số lời gọi tam giác đó.

## 6. Làm tròn từng năm và làm tròn ở cuối

Quy định ngân hàng yêu cầu tiền lãi mỗi năm làm tròn xuống tới đồng trước khi cộng vào số dư. Phần lãi đã làm tròn trở thành số dư đầu năm tiếp theo, nên làm tròn một lần ở cuối có thể cho kết quả khác.

| Số tiền | Lãi suất | Số năm | Làm tròn từng năm | Làm tròn ở cuối |
|---:|---:|---:|---:|---:|
| 1 đồng | 50% | 2 | 1 đồng | 2 đồng |

Tính từng năm: năm 1 lãi `1 * 50 // 100 = 0`, số dư vẫn là 1; năm 2 lãi tiếp tục bằng 0, số dư cuối là 1 đồng.

Tính một lần ở cuối: `1 * 1.5 * 1.5 = 2.25`, làm tròn xuống cuối kỳ thành 2 đồng. Hai kết quả khác nhau, nên phải làm tròn xuống từng năm đúng theo quy định.
