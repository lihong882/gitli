#include <stdio.h>

int main()
{
    int A[10];
    int i, j, k;

    printf("请输入十个数:\n");
    for (i = 0; i < 10; i++) {
        scanf("%d", &A[i]);
    }

    for (j = 0; j < 9; j++) {
        for (i = 0; i < 9 - j; i++) {
            if (A[i] > A[i + 1]) {
                k        = A[i];
                A[i]     = A[i + 1];
                A[i + 1] = k;
            }
        }
    }

    printf("从小到大排序为:\n");
    for (i = 0; i < 10; i++) {
        printf("%d ", A[i]);
    }
    printf("\n");

    return 0;
}
