[ComponentEditorProps(category: "Andx/Fennek", description: "Moves the lid of a roof hatch with the hatch door of the seat below it")]
class Andx_FennekHatchComponentClass : ScriptComponentClass
{
}

//! Belongs on the entity with the seat. The game handles the hatch as a door and moves the occupant (turn-out key),
//! this component moves the lid and shifts the occupant under the middle of the opening.
class Andx_FennekHatchComponent : ScriptComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.EditBox, desc: "Signal of the lid's procedural animation")]
	protected string m_sSignalName;

	[Attribute(defvalue: "", uiwidget: UIWidgets.EditBox, desc: "Signal that moves the seat's bone, and with it the occupant, under the middle of the opening")]
	protected string m_sSeatSignalName;

	protected static const int INTERVAL = 150;

	protected bool m_bOut;
	protected bool m_bOpen;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (!GetGame().InPlayMode())
			return;

		GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected BaseCompartmentSlot FindSeat(IEntity owner)
	{
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(owner.FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return null;

		array<BaseCompartmentSlot> seats = {};
		manager.GetCompartments(seats);
		foreach (BaseCompartmentSlot seat : seats)
		{
			if (seat.CanTurnOut())
				return seat;
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		BaseCompartmentSlot seat = FindSeat(owner);
		if (!seat)
			return;

		// a turret without operator puts its animations to sleep, the lid would freeze
		if (!seat.GetOccupant())
		{
			GenericComponent animations = GenericComponent.Cast(owner.FindComponent(ProcAnimComponent));
			if (animations && !animations.IsActive())
				animations.Activate(owner);
		}

		bool outside = seat.GetOccupant() && seat.IsOccupantTurnedOut();
		bool open = outside || seat.GetManager().IsDoorOpen(seat.GetTurnOutDoorIndex());
		if (outside == m_bOut && open == m_bOpen)
			return;

		m_bOut = outside;
		m_bOpen = open;

		// the game replicates door and occupant, so every computer moves its own lid. The turret belongs to the gunner's computer: signals set by the server would not get through
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (!signals)
			return;

		signals.SetSignalValue(signals.AddOrFindSignal(m_sSignalName), open);
		signals.SetSignalValue(signals.AddOrFindSignal(m_sSeatSignalName), outside);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		super.OnDelete(owner);
	}
}
