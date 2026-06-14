const gauge = echarts.init(
    document.getElementById("gauge")
);

const chart = echarts.init(
    document.getElementById("chart")
);

async function loadCurrent() {

    const r =
        await fetch("/api/current");

    const data =
        await r.json();

    document.getElementById(
        "temperature"
    ).innerHTML =
        data.temperature.toFixed(1) + " °C";

    document.getElementById(
        "timestamp"
    ).innerHTML =
        "Letzter Messwert: "
        + new Date(
            data.timestamp
        ).toLocaleString(
        "de-DE",
        {
            day: "2-digit",
            month: "2-digit",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        }
    );

    gauge.setOption({

        series:[{

            type:"gauge",

            min:-20,
            max:40,

            progress:{
                show:true
            },

            detail:{
                formatter:
                "{value} °C"
            },

            data:[{
                value:data.temperature
            }]
        }]
    });
}

async function loadHistory(range) {

    const r =
      await fetch(
      "/api/history?range="
      + range
      );

    const data =
      await r.json();

    chart.setOption({

        tooltip:{
            trigger:"axis"
        },

        xAxis:{

            type:"category",

            data:data.map(
                d => new Date(
                    d.time
                ).toLocaleString(
        	"de-DE",
        	{
            		day: "2-digit",
            		month: "2-digit",
            		year: "numeric",
            		hour: "2-digit",
            		minute: "2-digit"
        	}
            	)
	)
        },

        yAxis:{
            type:"value"
        },

        dataZoom:[
            {type:"inside"},
            {type:"slider"}
        ],

        series:[{

            name:"Temperatur",

            type:"line",

            smooth:true,

            showSymbol:false,
	    emphasis:{
                focus:"series"
            },

            data:data.map(
                d => d.temperature
            )
        }]
    });
}

document
.querySelectorAll("button")
.forEach(btn => {

    btn.addEventListener(
        "click",
        () => loadHistory(
            btn.dataset.range
        )
    );
});

loadCurrent();
loadHistory("24h");

setInterval(
    loadCurrent,
    60000
);
