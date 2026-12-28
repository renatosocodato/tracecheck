// Enumerate irreducible covers of the first measurement's feasible readings.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using Mask = unsigned long long;
struct Window { int start, end; bool has(int i) const {return start<=i && i<end;} };
constexpr int M=28;
struct Search {
    Mask bad[M][M][6]={};
    int chosen[M], largest=0, m, k;
    Mask masks[M], suffix[M+1];
    int distinct[M], count;
    vector<int> witness;
    bool dfs(int start,int depth,Mask remaining){
        if(!remaining){
            largest=max(largest,depth);
            // A family of four would invalidate the local reduction argument.
            // Stop here for separate study of alternative first windows.
            if(depth<4) return false;
            witness.assign(chosen,chosen+depth+1);
            return true;
        }
        if(remaining & suffix[start]) return false;
        for(int p=start;p<count;++p){
            Mask next=remaining & masks[p];
            if(next==remaining) continue;
            bool minimal=true;
            for(int i=1;i<=depth;++i){
                Mask others=masks[p];
                for(int j=1;j<=depth;++j) if(j!=i) others &= bad[chosen[0]][chosen[j]][k];
                if(!(others & ~bad[chosen[0]][chosen[i]][k])) {minimal=false;break;}
            }
            if(!minimal) continue;
            chosen[depth+1]=distinct[p];
            if(dfs(p+1,depth+1,next)) return true;
        }
        return false;
    }
    bool check(int a){
        chosen[0]=a;
        count=0;
        for(int b=0;b<m;++b) if(a!=b){
            Mask v=bad[a][b][k];
            if(find(masks,masks+count,v)==masks+count){
                masks[count]=v;
                distinct[count++]=b;
            }
        }
        suffix[count]=~0ULL;
        for(int j=count-1;j>=0;--j) suffix[j]=suffix[j+1]&masks[j];
        return dfs(0,0,~0ULL);
    }
};
template<int n> void scan(int trials,int length,bool grid){
    mt19937 rng(521);
    vector<Window> w;
    for(int len=1;len<=length;++len)
        for(int i=0;i+len<=n;++i) w.push_back({i,i+len});
    int m=w.size();
    assert(m<=M);
    int totals[M+1]={}, skipped=0;
    for(int trial=0;trial<trials;++trial){
        int node[n+1],t[n],lo[n],hi[n],low=0,high=0;
        int digits=trial/2;
        for(int &v:node){v=3+(grid ? digits%2 : rng()%2); digits/=2;}
        for(int i=0;i<n;++i){
            t[i]=1+(grid ? digits%3 : rng()%4);
            digits/=3;
            low+=(lo[i]=node[i]+node[i+1]-6);
            high+=(hi[i]=2*t[i]);
        }
        if(high==low){++skipped; continue;}
        int phase=grid ? trial%2 : rng()%2;
        array<int,5> tau;
        for(int i=0;i<5;++i){
            tau[i]=10*low+(2*i+1)*(high-low);
            if(!grid && trial%2) tau[i]=10*low+1+rng()%(10*(high-low));
        }
        sort(tau.begin(),tau.end());
        if(adjacent_find(tau.begin(),tau.end())!=tau.end()){++skipped;continue;}
        int rank[64]={};
        for(int i=low;i<=high;++i) for(int v:tau) rank[i]+=v<=10*i;
        Search s;
        s.m=m;
        for(int a=0;a<m;++a) for(int b=a+1;b<m;++b){
            int L[4]={},U[4]={};
            for(int i=0;i<n;++i){
                int g=w[a].has(i)+2*w[b].has(i);
                L[g]+=lo[i]; U[g]+=hi[i];
            }
            for(int x=phase-2;x<=U[1]+U[3];x+=2)
            for(int y=phase-2;y<=U[2]+U[3];y+=2){
                int l=max({L[3],x-U[1],y-U[2]}),u=min({U[3],x+2-L[1],y+2-L[2]});
                if(l>u) continue;
                int lower=L[0]+max({l+L[1]+L[2],x+L[2],y+L[1],x+y-u});
                int upper=U[0]+min({u+U[1]+U[2],x+2+U[2],y+2+U[1],x+y+4-l});
                for(int k=1;k<=rank[upper]-rank[lower];++k){
                    s.bad[a][b][k]|=1ULL<<((x+2)/2);
                    s.bad[b][a][k]|=1ULL<<((y+2)/2);
                }
            }
        }
        for(int a=0;a<m;++a) for(s.k=1;s.k<=5;++s.k) if(s.check(a)){
            cout<<trial<<" "<<s.k<<" ";
            for(int v:t) cout<<v;
            cout<<" ";
            for(int v:node) cout<<v;
            cout<<" "<<phase;
            for(int v:tau) cout<<" "<<v;
            for(int i:s.witness){
                cout<<" ";
                for(int j=w[i].start;j<w[i].end;++j) cout<<char('A'+j);
            }
            cout<<endl;
            goto done;
        }
        done: ++totals[min(4,s.largest)];
    }
    cerr<<n<<","<<length<<","<<trials<<","<<skipped;
    for(int i=0;i<=4;++i) cerr<<","<<totals[i];
    cerr<<endl;
}
int main(){
    cerr<<"gaps,max_length,proposals,skipped,none,one,two,three,four_or_more"<<endl;
    scan<4>(5184,4,true);
    scan<5>(31104,5,true);
    scan<6>(186624,6,true);
    scan<7>(30000,7,false);
}
