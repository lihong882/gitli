#include <stdio.h>

int main()
{
    int A[20];

    A[0] = 1;
    A[1] = 1;

    printf("%d\n", A[0]);
    printf("%d\n", A[1]);

    for (int i = 2; i < 20; i++) {
        A[i] = A[i - 1] + A[i - 2];
        printf("%d\n", A[i]);
    }

    return 0;
}
