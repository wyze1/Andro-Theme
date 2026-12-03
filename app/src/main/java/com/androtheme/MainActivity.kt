package com.androtheme

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.Drawable
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.GridView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

/** Shows every icon in this pack and how to turn it on in Lawnchair. */
class MainActivity : Activity() {

    private data class Icon(val res: String, val label: String)

    private lateinit var all: List<Icon>
    private var shown: List<Icon> = emptyList()
    private val cache = HashMap<String, Drawable?>()

    private fun dp(v: Int) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v.toFloat(), resources.displayMetrics).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        all = assets.open("icons.tsv").bufferedReader().readLines()
            .mapNotNull { line -> line.split('\t').takeIf { it.size == 2 }?.let { Icon(it[0], it[1]) } }
        shown = all

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(16), dp(16), 0)
        }
        root.addView(TextView(this).apply {
            text = getString(R.string.app_name)
            textSize = 24f
        })
        root.addView(TextView(this).apply {
            text = "${all.size} icons. To use them in Lawnchair: long-press the home screen → Home settings → " +
                "General → Icon style (Icon pack) → ${getString(R.string.app_name)}.\n" +
                "Tip: in that menu you can also pick the icon shape. Apps without a matching icon keep their own."
            textSize = 14f
            setPadding(0, dp(8), 0, dp(8))
        })
        root.addView(Button(this).apply {
            text = "Open Lawnchair"
            setOnClickListener { openLawnchair() }
        })
        val search = EditText(this).apply {
            hint = "Search icons"
            setSingleLine()
        }
        root.addView(search)

        val grid = GridView(this).apply {
            numColumns = GridView.AUTO_FIT
            columnWidth = dp(84)
            stretchMode = GridView.STRETCH_COLUMN_WIDTH
            verticalSpacing = dp(12)
            clipToPadding = false
            setPadding(0, dp(8), 0, dp(24))
        }
        val adapter = IconAdapter()
        grid.adapter = adapter
        root.addView(grid, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))

        search.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) {
                val q = s.toString().trim()
                shown = if (q.isEmpty()) all else all.filter { it.label.contains(q, ignoreCase = true) }
                adapter.notifyDataSetChanged()
            }
        })
        setContentView(root)
    }

    private fun openLawnchair() {
        val launch = listOf("app.lawnchair", "app.lawnchair.play")
            .firstNotNullOfOrNull { packageManager.getLaunchIntentForPackage(it) }
        if (launch != null) {
            startActivity(launch)
        } else {
            Toast.makeText(this, "Lawnchair isn't installed. Get it from the Play Store.", Toast.LENGTH_LONG).show()
            runCatching {
                startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse("market://details?id=app.lawnchair.play")))
            }
        }
    }

    private fun drawable(res: String): Drawable? = cache.getOrPut(res) {
        val id = resources.getIdentifier(res, "drawable", packageName)
        if (id == 0) null else getDrawable(id)
    }

    private inner class IconAdapter : BaseAdapter() {
        override fun getCount() = shown.size
        override fun getItem(position: Int) = shown[position]
        override fun getItemId(position: Int) = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val cell = convertView as? LinearLayout ?: LinearLayout(this@MainActivity).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER_HORIZONTAL
                addView(ImageView(context), LinearLayout.LayoutParams(dp(56), dp(56)))
                addView(TextView(context).apply {
                    textSize = 11f
                    gravity = Gravity.CENTER
                    maxLines = 2
                    setTextColor(Color.LTGRAY)
                })
            }
            val icon = shown[position]
            (cell.getChildAt(0) as ImageView).setImageDrawable(drawable(icon.res))
            (cell.getChildAt(1) as TextView).text = icon.label
            return cell
        }
    }
}
