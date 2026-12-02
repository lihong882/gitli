:- initialization(run).

run :-
    consult('C:/Users/li091/Pictures/prolong.pl'),
    write('loaded'), nl,
    area(pizza3,N), write('area(pizza3,N) -> N = '), write(N), nl,
    (   betterdeal(pizza1,pizza3)
    ->  write('betterdeal(pizza1,pizza3) -> yes')
    ;   write('betterdeal(pizza1,pizza3) -> no')
    ), nl,
    (   betterdeal(pizza2,pizza3)
    ->  write('betterdeal(pizza2,pizza3) -> yes')
    ;   write('betterdeal(pizza2,pizza3) -> no')
    ), nl,
    halt.
