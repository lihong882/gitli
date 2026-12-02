% Pizza deal: square / round / isosceles right triangle
% NOTE: GNU Prolog IGNORES clauses of the same predicate that are not
% contiguous, so the facts are grouped by predicate, not by pizza.

priceof(pizza1,10).
priceof(pizza2,12).
priceof(pizza3,9).

sizeof(pizza1,12).          % square : side length
sizeof(pizza2,14).          % round  : diameter
sizeof(pizza3,16).          % triangle : leg length

shapeof(pizza1,square).
shapeof(pizza2,round).
shapeof(pizza3,triangle).

% PizzaX is a better deal than PizzaY if its price per square inch is lower
betterdeal(PizzaX,PizzaY) :-
    squareinchprice(PizzaX,Amount1),
    squareinchprice(PizzaY,Amount2),
    Amount1 < Amount2.

% square: area = side * side
area(Pizza,Squareinches) :-
    sizeof(Pizza,Side),
    shapeof(Pizza,square),
    Squareinches is Side * Side.

% round: area = pi * r^2, r = diameter / 2
area(Pizza,Squareinches) :-
    sizeof(Pizza,Diameter),
    shapeof(Pizza,round),
    Radius is Diameter/2,
    Squareinches is 3.142 * (Radius * Radius).

% isosceles right triangle: area = leg * leg / 2
area(Pizza,Squareinches) :-
    sizeof(Pizza,Leg),
    shapeof(Pizza,triangle),
    Squareinches is (Leg * Leg) / 2.

% price per square inch = price / area
squareinchprice(Pizza,Amount) :-
    area(Pizza,Squareinches),
    priceof(Pizza,Dollars),
    Amount is Dollars / Squareinches.
