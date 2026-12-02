:- initialization(run).

run :-
    consult('pizza.pl'),
    area(pizza3, N), write('area(pizza3,N)   -> N = '), write(N), nl,
    (   betterdeal(pizza1, pizza3)
    ->  write('betterdeal(pizza1,pizza3) -> yes')
    ;   write('betterdeal(pizza1,pizza3) -> no')
    ), nl,
    (   betterdeal(pizza2, pizza3)
    ->  write('betterdeal(pizza2,pizza3) -> yes')
    ;   write('betterdeal(pizza2,pizza3) -> no')
    ), nl,
    nl,
    area(pizza1, A1), write('area(pizza1) = '), write(A1), nl,
    area(pizza2, A2), write('area(pizza2) = '), write(A2), nl,
    squareinchprice(pizza1, P1), write('unit price pizza1 = '), write(P1), nl,
    squareinchprice(pizza2, P2), write('unit price pizza2 = '), write(P2), nl,
    squareinchprice(pizza3, P3), write('unit price pizza3 = '), write(P3), nl,
    halt.
