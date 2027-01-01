Shader "Cloudbell/Sun"
{
    Properties
    {
        _Breeze ("Wind strength", Float) = 0
        _Surface ("Meadow layer", Float) = 0
        _Meadows ("Meadow atlas", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Breeze;
                float _Surface;
            CBUFFER_END
            float _CloudRegion;
            float _CloudTime;
            TEXTURE2D(_Meadows);
            SAMPLER(sampler_Meadows);
            struct Input { float4 vertex : POSITION; float3 normal : NORMAL; float4 color : COLOR; };
            struct Varying { float4 vertex : SV_POSITION; float3 color : COLOR; float2 uv : TEXCOORD0; };
            Varying vert(Input v)
            {
                Varying o;
                float3 positionWS = TransformObjectToWorld(v.vertex.xyz);
                float wave = sin(_CloudTime * 1.8 + positionWS.z * 1.3 + positionWS.x);
                positionWS.x += wave * _Breeze * v.vertex.y * v.vertex.y * .085;
                o.vertex = TransformWorldToHClip(positionWS);
                float3 normal = TransformObjectToWorldNormal(v.normal);
                float light = max(0, dot(normal, normalize(float3(-.48,.85,-.38))));
                float3 tint = float3(.65,.69,.81) + light * float3(.57,.51,.38);
                if (_CloudRegion==4) tint*=float3(.7,.7,.95);
                if (_Breeze==1) tint*=.72+.36*smoothstep(.05,.62,v.vertex.y);
                float mist = smoothstep(14,85, o.vertex.w);
                o.color = lerp(v.color.rgb * tint,float3(.79,.93,.98),mist);
                float tile = positionWS.x < -13 ? 1 : positionWS.x > 13 ? 2 : 0;
                float2 local = positionWS.xz - float2(sign(positionWS.x)*step(13,abs(positionWS.x))*26,0);
                o.uv = (float2(tile,_CloudRegion)+.5+local/21)/float2(3,5);
                o.uv.y = 1-o.uv.y;
                if (_Surface>0)
                {
                    float value=_Surface==2 ? .7+v.vertex.y*2.4 : v.vertex.y < -.01 ? .7 : 1;
                    o.color=float3(value,value,value);
                }
                #ifndef UNITY_COLORSPACE_GAMMA
                o.color = SRGBToLinear(o.color);
                #endif
                return o;
            }
            half4 frag(Varying i) : SV_Target
            {
                if (_Surface>0) i.color*=SAMPLE_TEXTURE2D(_Meadows,sampler_Meadows,i.uv).rgb;
                return half4(i.color,1);
            }
            ENDHLSL
        }
    }
}
