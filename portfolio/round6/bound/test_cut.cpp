// Verify the cut criterion against direct enumeration on the four independent parts.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;

int main(){
    cout<<"cell_ticks,max_part,active,blocked,separated,exact_low,exact_high\n";
    for(int u:{2,3,4}){
        long long active=0,blocked=0,split=0,left=0,right=0;
        for(int a=0;a<=6;++a) for(int b=0;b<=6;++b)
        for(int c=0;c<=6;++c) for(int d=0;d<=6;++d)
        for(int p=-u;p<=a+c;++p) for(int off=0;off<u;++off){
            // Each compatible second bin stores extremes of total residence.
            int low[20],high[20];
            fill_n(low,20,100);
            fill_n(high,20,-1);
            for(int i=0;i<=a;++i) for(int j=0;j<=b;++j)
            for(int h=0;h<=c;++h) if(p<=i+h && i+h<=p+u){
                int y=j+h;
                for(int q=off-u;q<=y;q+=u) if(y<=q+u){
                    low[q+u]=min(low[q+u],i+j+h);
                    high[q+u]=max(high[q+u],i+j+h+d);
                }
            }
            for(int s=max(0,p)+1;s<=min(p+u,a+c)+b+d;++s)
            for(int t=s;t<=min(p+u,a+c)+b+d;++t){
                ++active;
                bool bad=false;
                for(int j=0;j<20;++j) bad |= low[j]<s && high[j]>=t;
                int l=min(s,s-p+c),r=max(t-d-a,t-d-p-u);
                int q=l+((off-l)%u+u)%u;
                assert(bad==(q>=r));
                blocked+=bad;
                split+=!bad;
                left+=(q==l && q<r);
                right+=(q==r);
            }
        }
        cout<<u<<",6,"<<active<<","<<blocked<<","<<split<<","<<left<<","<<right<<"\n";
    }
}
