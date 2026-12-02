#include <stdio.h>

/* 方式 A：数组 + 长度，最通用 */
void printInts(const int *a, int n)
{
    int i;
    for (i = 0; i < n; i++)
        printf("%d ", a[i]);
    printf("\n");
}

/* 方式 B：二维数组，第二维必须写常量 */
void printMatrix(int m[][3], int rows)
{
    int i, j;
    for (i = 0; i < rows; i++) {
        for (j = 0; j < 3; j++)
            printf("%4d", m[i][j]);
        printf("\n");
    }
}

/* 坑：形参是指针，sizeof 拿不到元素个数 */
void sizeofTrap(int a[5])
{
    printf("  函数内 sizeof(a)   = %u  （64 位指针大小）\n",
           (unsigned)sizeof(a));
    printf("  函数内 sizeof(a[0]) = %u\n", (unsigned)sizeof(a[0]));
}

int main(void)
{
    int a[5] = {1, 2, 3, 4, 5};
    int b[2][3] = {{1, 2, 3}, {4, 5, 6}};
    char s[] = "hello";
    int i, n;

    printf("1) 下标循环打印一维数组：\n   ");
    for (i = 0; i < 5; i++)
        printf("%d ", a[i]);
    printf("\n");

    printf("2) 指针遍历：\n   ");
    {
        const int *p = a;
        for (i = 0; i < 5; i++)
            printf("%d ", *p++);
    }
    printf("\n");

    n = (int)(sizeof a / sizeof a[0]);
    printf("3) sizeof 求长度：n = %d\n", n);

    printf("4) 函数打印（传数组 + 长度）：\n   ");
    printInts(a, n);

    printf("5) 二维数组双重循环：\n");
    for (i = 0; i < 2; i++) {
        int j;
        for (j = 0; j < 3; j++)
            printf("%4d", b[i][j]);
        printf("\n");
    }

    printf("6) 函数打印二维数组（第二维写常量 3）：\n");
    printMatrix(b, 2);

    printf("7) 字符数组：\n");
    printf("   %%s 整体输出 : %s\n", s);
    printf("   %%c 逐字符输出: ");
    for (i = 0; s[i] != '\0'; i++)
        printf("%c", s[i]);
    printf("\n");

    printf("8) sizeof 的坑：\n");
    printf("  main 内 sizeof(a)   = %u\n", (unsigned)sizeof(a));
    sizeofTrap(a);

    return 0;
}
