#include <stdio.h>

int main()
{
    int a[10];
    int i, j, t;

    printf("请输入10个整数：\n");
    for (i = 0; i < 10; i++) {
        scanf("%d", &a[i]);
    }

    /* 冒泡排序：10个数最多需要 9 趟 */
    for (i = 0; i < 9; i++) {
        for (j = 0; j < 9 - i; j++) {
            if (a[j] > a[j + 1]) {
                t        = a[j];
                a[j]     = a[j + 1];
                a[j + 1] = t;
            }
        }
    }

    printf("排序后：\n");
    for (i = 0; i < 10; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");

    return 0;
}
