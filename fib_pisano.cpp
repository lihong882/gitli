#include<stdio.h>
#include<string.h>
#define MOD 10007
//求模的Pisano_period
long long get_pisano_period(long long m)
{
	long long a=1,b=1;
	long long period=0;
	while(1)
	{
		long long c=(a+b)%m;
		a=b;
		b=c;
		period++;
		if(a==1&&b==1)
		break;
	}
	return period;//算皮萨罗周期
 }
// 字符串大数对mod取模,Fn mod m=Fn mod period mod m
long long str_mod(const char*s,long long mod)
{
	long long res=0;
	for(int i=0;s[i];i++){
		res=(res*10+(s[i]-'0'))%mod;
	}
	return res;
 }
// 求第几项的余数 ,b=Fk mod 10007
long long fib_mod(long long k)
{
	if(k==1||k==2)
	return 1;
	long long a=1;
	long long b=1;
	for(int i=3;i<=k;i++)
	{

		long long c=(a+b)%MOD;
		a=b;
		b=c;
	}
	return b;
}
int main()
{
 char n_str[100];
 scanf("%s",n_str);
 long long p=get_pisano_period(MOD);
 long long r=str_mod(n_str,p);
 if(r==0)
  r=p;
 long long ans=fib_mod(r);
 printf("%lld\n",ans);
 return  0;

}
