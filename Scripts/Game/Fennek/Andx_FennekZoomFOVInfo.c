//! Zoom in fixed steps of any size. The game's own class only knows steps of the same size
[BaseContainerProps()]
class Andx_FennekZoomFOVInfo : SCR_SightsZoomFOVInfo
{
	[Attribute("", UIWidgets.Auto, desc: "Magnification of every step, rising")]
	protected ref array<float> m_aZooms;

	//------------------------------------------------------------------------------------------------
	override array<float> ZoomsToArray()
	{
		if (!m_aZooms || m_aZooms.IsEmpty())
			return super.ZoomsToArray();

		array<float> zooms = {};
		zooms.Copy(m_aZooms);
		m_iStepsCount = zooms.Count();
		return zooms;
	}

	//------------------------------------------------------------------------------------------------
	override protected float GetZoom(int i, int count)
	{
		if (!m_aZooms || m_aZooms.IsEmpty())
			return super.GetZoom(i, count);

		return m_aZooms[Math.ClampInt(i, 0, m_aZooms.Count() - 1)];
	}
}
