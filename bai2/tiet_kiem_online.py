def balance_after(principal, rate, years):
    # Số dư sau years năm; lãi được làm tròn xuống mỗi năm.
    if years == 0:
        return principal

    previous_balance = balance_after(principal, rate, years - 1)
    interest = previous_balance * rate // 100
    return previous_balance + interest


def history(principal, rate, years):
    # Lịch sử số dư từ năm 0 đến năm years.
    if years == 0:
        return [principal]

    balances = history(principal, rate, years - 1)
    previous_balance = balances[-1]
    interest = previous_balance * rate // 100
    balances.append(previous_balance + interest)
    return balances


print("Gửi 10.000.000đ, lãi 6%/năm, sau 1 năm:", balance_after(10000000, 6, 1))
print("Gửi 10.000.000đ, lãi 6%/năm, sau 3 năm:", balance_after(10000000, 6, 3))
print("Lịch sử 3 năm:", history(10000000, 6, 3))
print("Rút ngay trong năm đầu (0 năm):", balance_after(10000000, 6, 0))
