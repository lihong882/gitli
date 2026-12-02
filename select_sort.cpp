#include <stdio.h>

void select_sort(int a[], int n)
{
    int i, j, min, t;

    for (i = 0; i < n - 1; i++) {
        min = i;                        /* 先假定 a[i] 是剩下的数里最小的 */
        for (j = i + 1; j < n; j++) {   /* 在后面的数里找更小的 */
            if (a[j] < a[min]) {
                min = j;                /* 只记下标，先不交换 */
            }
        }
        if (min != i) {                 /* 找到了更小的，才和 a[i] 换 */
            t = a[i];
            a[i] = a[min];
            a[min] = t;
        }
    }
}

int main()
{
    int a[10];
    int i;

    printf("请输入十个数:\n");
    for (i = 0; i < 10; i++) {
        scanf("%d", &a[i]);
    }

    select_sort(a, 10);

    printf("从小到大排序为:\n");
    for (i = 0; i < 10; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");

    return 0;
}
