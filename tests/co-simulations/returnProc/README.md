# Return Proc tests

## One return tests table

```
-------------------------------------------
|                  Return                 |
|-----------------------------------------|
| SingleOneReg | SingleNRegs | ArrayNRegs |
|-----------------------------------------|
|      0       |      -       |     -     |
------------------------------------------|
```

## Three returns tests table

```
-------------------------------------------
|                  Return                 |
|-----------------------------------------|
| SingleOneReg | SingleNRegs | ArrayNRegs |
|-----------------------------------------|
|      1       |      -       |     -     |
------------------------------------------|
```

## 0
Test checking `proc` with 1 return.
The rutrn is single with `SingleOneReg` access type.
The test also checks if the exit signal is generated correctly.

## 1
Test checking `proc` with 19-, 13-, and 7-bit returns.
All three returns use `SingleOneReg` access. The first two share one register,
and the third uses the next register.
The test also checks if the exit signal is generated correctly.
