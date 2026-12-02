/* 二维数组转置：四种不同的传参方式
 * src 有 dimY 行、dimX 列；dst 有 dimX 行、dimY 列
 * 本例取 dimY = ROWS = 3, dimX = COLS = 4
 */
#include <stdio.h>
#include <string.h>

#define MAXDIM 16   /* 缓冲区最大边长，够本题用即可 */
#define ROWS   3    /* src 的行数 dimY */
#define COLS   4    /* src 的列数 dimX */

/* ---------------- 校验和打印 ---------------- */

/* 校验 dst 是否为 src 的转置。约定 src[i][j] = i*COLS + j + 1 */
static int verify(int dst[][MAXDIM], int rows, int cols)
{
    int i, j;
    /* dst 共 cols 行，每行 rows 个元素 */
    for (j = 0; j < cols; j++)
        for (i = 0; i < rows; i++)
            if (dst[j][i] != i * cols + j + 1)
                return 0;
    return 1;
}

static void printMatrix(const char *tag, int m[][MAXDIM], int rows, int cols)
{
    int i, j;
    printf("  %s (%d 行 x %d 列):\n", tag, rows, cols);
    for (i = 0; i < rows; i++) {
        printf("    ");
        for (j = 0; j < cols; j++)
            printf("%4d", m[i][j]);
        printf("\n");
    }
}

/* ---------------- 四种转置函数 ---------------- */

/* 方法一：形参写成二维数组 int dst[][MAXDIM]
 * 第一维长度被忽略，编译器实际把它调整为 int (*dst)[MAXDIM] */
void transpose2d(int dst[][MAXDIM], int src[][MAXDIM], int rows, int cols)
{
    int i, j;
    for (i = 0; i < rows; i++)
        for (j = 0; j < cols; j++)
            dst[j][i] = src[i][j];
}

/* 方法二：形参写成行指针 int (*p)[MAXDIM]
 * 与方法一同类型同语义，改用指针写法强调“一行有 MAXDIM 个 int” */
void transposeRowPtr(int (*dst)[MAXDIM], int (*src)[MAXDIM], int rows, int cols)
{
    int i, j;
    for (i = 0; i < rows; i++)
        for (j = 0; j < cols; j++)
            *(*(dst + j) + i) = *(*(src + i) + j);
}

/* 方法三：只传首元素地址 int *
 * 二维数组在内存里是连续的行优先存储，dst[j][i] 位于 dst + j*MAXDIM + i */
void transposeFlat(int *dst, int *src, int rows, int cols)
{
    int i, j;
    for (i = 0; i < rows; i++)
        for (j = 0; j < cols; j++)
            dst[j * MAXDIM + i] = src[i * MAXDIM + j];
}

/* 方法四：指针数组 int *dst[]（等价于 int **dst）
 * 每个元素指向一行，行与行可以不连续，适合动态分配的场景 */
void transposePtrArray(int *dst[], int *src[], int rows, int cols)
{
    int i, j;
    for (i = 0; i < rows; i++)
        for (j = 0; j < cols; j++)
            dst[j][i] = src[i][j];
}

/* ---------------- 主函数：逐个调用并验证 ---------------- */

int main(void)
{
    int src[MAXDIM][MAXDIM];
    int dst[MAXDIM][MAXDIM];
    int *srcRows[MAXDIM];
    int *dstRows[MAXDIM];
    int i, j, ok, all = 1;

    /* 造数据：src[0..ROWS-1][0..COLS-1] = 1, 2, ..., ROWS*COLS */
    memset(src, 0, sizeof src);
    for (i = 0; i < ROWS; i++)
        for (j = 0; j < COLS; j++)
            src[i][j] = i * COLS + j + 1;

    printf("原数组 src = %d 行 x %d 列\n", ROWS, COLS);
    printMatrix("src", src, ROWS, COLS);

    /* ---- 方法一：二维数组形参 ---- */
    memset(dst, 0, sizeof dst);
    transpose2d(dst, src, ROWS, COLS);
    printf("\n[方法一] 二维数组形参 int dst[][MAXDIM]\n");
    printMatrix("dst", dst, COLS, ROWS);
    ok = verify(dst, ROWS, COLS);
    all = all && ok;
    printf("  -> %s\n", ok ? "PASS" : "FAIL");

    /* ---- 方法二：行指针形参 ---- */
    memset(dst, 0, sizeof dst);
    transposeRowPtr(dst, src, ROWS, COLS);
    printf("\n[方法二] 行指针形参 int (*dst)[MAXDIM]\n");
    printMatrix("dst", dst, COLS, ROWS);
    ok = verify(dst, ROWS, COLS);
    all = all && ok;
    printf("  -> %s\n", ok ? "PASS" : "FAIL");

    /* ---- 方法三：一维指针形参 ---- */
    memset(dst, 0, sizeof dst);
    transposeFlat(&dst[0][0], &src[0][0], ROWS, COLS);
    printf("\n[方法三] 一维指针形参 int *dst（行优先下标换算）\n");
    printMatrix("dst", dst, COLS, ROWS);
    ok = verify(dst, ROWS, COLS);
    all = all && ok;
    printf("  -> %s\n", ok ? "PASS" : "FAIL");

    /* ---- 方法四：指针数组形参 ---- */
    memset(dst, 0, sizeof dst);
    for (i = 0; i < ROWS; i++)
        srcRows[i] = src[i];
    for (j = 0; j < COLS; j++)
        dstRows[j] = dst[j];
    transposePtrArray(dstRows, srcRows, ROWS, COLS);
    printf("\n[方法四] 指针数组形参 int *dst[]\n");
    printMatrix("dst", dst, COLS, ROWS);
    ok = verify(dst, ROWS, COLS);
    all = all && ok;
    printf("  -> %s\n", ok ? "PASS" : "FAIL");

    printf("\n%s\n", all ? "四种方法结果全部正确" : "存在结果错误的方法");
    return all ? 0 : 1;
}
