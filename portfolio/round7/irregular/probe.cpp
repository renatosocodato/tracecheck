#include <algorithm>
#include <array>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
struct Option{int c,d,o;};
template<int m> void search(int u,int trials){
    mt19937 rng(701);
    int candidates=0,pairs=0;
    for(int trial=0;trial<trials;trial++){
        int W=(m-2)*u+rng()%(7*u), Z=1+rng()%(12*u), off=rng()%u;
        array<int,m> t;
        for(int &v:t) v=1+rng()%(W+Z);
        sort(t.begin(),t.end());
        if(adjacent_find(t.begin(),t.end())!=t.end()) continue;
        vector<int> p;
        vector<pair<int,int>> active;
        for(int x=off-u;x<=W;x+=u){
            int l=0,r=m-1;
            while(l<m && x>=t[l]) l++;
            while(r>=0 && t[r]>x+u+Z) r--;
            if(l<r){p.push_back(x);active.emplace_back(l,r);}
        }
        if(p.size()<m) continue;
        int n=p.size();
        int keys=0,prev=-1;
        for(int i=0;i<n;++i){
            int k=2*p[i]<=W-u?active[i].first:active[i].second+m;
            if(k!=prev) keys++;
            prev=k;
        }
        if(keys<m) continue;
        ++candidates;
        vector<Option> opts(1<<n,{-1,-1,-1});
        for(int c=0;c<=W;c++) for(int d=0;d<=Z;d++) for(int o=0;o<u;o++){
            int good=0;
            for(int i=0;i<n;++i){
                bool ok=true;
                for(int j=active[i].first;j<active[i].second;++j){
                    int l=min(t[j],t[j]-p[i]+c),r=t[j+1]-d-min(W-c,p[i]+u);
                    if(l+((o-l)%u+u)%u>=r){ok=false;break;}
                }
                good|=ok<<i;
            }
            opts[good]={c,d,o};
        }
        vector<int> masks;
        for(int h=1;h<(1<<n);++h) if(opts[h].c>=0) masks.push_back(h);
        for(int b=1;b<(1<<n);++b) if(__builtin_popcount(b)==m){
            int seen=0;
            for(int h:masks) if(__builtin_popcount(h&b)==1) seen|=h&b;
            if(seen!=b) continue;
            ++pairs;
            cout<<m<<" "<<u<<" "<<W<<" "<<Z<<" "<<off<<" t";
            for(int v:t)cout<<" "<<v;
            cout<<" p";
            for(int i=0;i<n;i++) if(b>>i&1) cout<<" "<<p[i];
            cout<<" masks";
            for(int h:masks) if(__builtin_popcount(h&b)==1) cout<<" "<<h<<":"<<opts[h].c<<","<<opts[h].d<<","<<opts[h].o;
            cout<<endl;
            break;
        }
        if(pairs==3)break;
    }
    cerr<<m<<" "<<u<<" "<<candidates<<" "<<pairs<<endl;
}
int main(){search<5>(3,300000);search<4>(3,30000);search<3>(3,30000);search<4>(6,300000);search<5>(6,500000);}
