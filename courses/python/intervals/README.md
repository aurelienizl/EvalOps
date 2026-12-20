## Objective

Read closed intervals until the end of input. Each line contains two space-separated integers, start and end, with start less than or equal to end. The intervals can arrive in any order.

Merge all overlapping intervals, including those that share an endpoint. Keep intervals separated by a gap distinct, even if the endpoints differ by one. Print the resulting intervals in ascending order of start, one pair per line separated by one space. Print nothing for empty input.

## Example input

```text
6 8
1 3
3 5
```

## Expected output

```text
1 5
6 8
```

## Submission

Submit only `main.py`.
