[ComponentEditorProps(category: "Andx/Fennek", description: "Keeps the weapon station away from open roof hatches")]
class Andx_FennekTraverseComponentClass : ScriptComponentClass
{
}

//! Sector that the gun must not enter while a lid is open
[BaseContainerProps(), SCR_BaseContainerCustomTitleField("m_sSignalName")]
class Andx_FennekTraverseZone
{
	protected static const float EDGE = 0.05; // degrees

	[Attribute(defvalue: "", uiwidget: UIWidgets.EditBox, desc: "Signal of the lid, on the turret or on the vehicle: 0 closed, 1 open")]
	string m_sSignalName;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.EditBox, desc: "Start of the sector in degrees, clockwise from the front")]
	float m_fFrom;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.EditBox, desc: "End of the sector in degrees, clockwise from the start")]
	float m_fTo;

	//------------------------------------------------------------------------------------------------
	//! \return clockwise angle from a to b, 0 to 360. A hair past b counts as 0: rounding must not let the gun slip over an edge
	static float Clockwise(float a, float b)
	{
		float angle = Math.Repeat(b - a, 360);
		if (angle > 360 - EDGE)
			return 0;

		return angle;
	}

	//------------------------------------------------------------------------------------------------
	bool Contains(float yaw)
	{
		float into = Clockwise(m_fFrom, yaw);
		return into > EDGE && into < Clockwise(m_fFrom, m_fTo) - EDGE;
	}
}

//! The game only knows one fixed traverse limit. This component stops the gun at the edge of a sector while the lid in it is
//! open, and turns the gun out of the sector when the lid is opened later.
class Andx_FennekTraverseComponent : ScriptComponent
{
	[Attribute(desc: "Sectors blocked by open lids")]
	protected ref array<ref Andx_FennekTraverseZone> m_aZones;

	protected static const float TURN_SPEED = 45; // degrees per second, while the gun makes way for a lid

	protected TurretComponent m_Turret;
	protected TurretControllerComponent m_Controller;
	protected RplComponent m_Rpl;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		m_Turret = TurretComponent.Cast(owner.FindComponent(TurretComponent));
		m_Controller = TurretControllerComponent.Cast(owner.FindComponent(TurretControllerComponent));
		m_Rpl = RplComponent.Cast(owner.FindComponent(RplComponent));
		if (m_Turret && m_Controller && m_aZones && !m_aZones.IsEmpty())
			SetEventMask(owner, EntityEvent.FRAME);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsOpen(IEntity owner, string signalName)
	{
		array<IEntity> places = {owner, owner.GetParent()};
		foreach (IEntity place : places)
		{
			if (!place)
				continue;

			SignalsManagerComponent signals = SignalsManagerComponent.Cast(place.FindComponent(SignalsManagerComponent));
			if (!signals)
				continue;

			int index = signals.FindSignal(signalName);
			if (index >= 0 && signals.GetSignalValue(index) > 0.5)
				return true;
		}

		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Only the machine that aims the station corrects it
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		if (m_Rpl && !m_Rpl.IsOwner())
			return;

		vector wanted = m_Turret.GetAimingRotationWanted();
		float now = m_Turret.GetAimingRotation()[0];
		float way = Math.Repeat(wanted[0] - now + 180, 360) - 180; // shorter way round, right is positive
		float allowed = way;

		foreach (Andx_FennekTraverseZone zone : m_aZones)
		{
			if (!IsOpen(owner, zone.m_sSignalName))
				continue;

			float toFrom = Andx_FennekTraverseZone.Clockwise(now, zone.m_fFrom);
			float toEnd = Andx_FennekTraverseZone.Clockwise(zone.m_fTo, now);
			if (zone.Contains(now))
			{
				// the lid was opened next to the gun: turn out over the nearer edge
				float back = Andx_FennekTraverseZone.Clockwise(zone.m_fFrom, now);
				float ahead = Andx_FennekTraverseZone.Clockwise(now, zone.m_fTo);
				if (back < ahead)
					allowed = -back - 0.5;
				else
					allowed = ahead + 0.5;

				allowed = Math.Clamp(allowed, -TURN_SPEED * timeSlice, TURN_SPEED * timeSlice);
				break;
			}

			if (allowed > 0)
				allowed = Math.Min(allowed, toFrom);
			else
				allowed = Math.Max(allowed, -toEnd);
		}

		if (Math.AbsFloat(allowed - way) < 0.01)
			return;

		wanted[0] = Math.Repeat(now + allowed + 180, 360) - 180;
		m_Controller.SetAimingAngles(wanted[0] * Math.DEG2RAD, wanted[1] * Math.DEG2RAD); // the turret alone does not move while a gunner aims
	}
}
